from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "safar.db"


def get_db_path() -> str:
    raw = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")
    if raw.startswith("sqlite:///"):
        path_part = raw[len("sqlite:///"):]
        p = Path(path_part)
        if not p.is_absolute():
            p = BASE_DIR / p
        p.parent.mkdir(parents=True, exist_ok=True)
        return str(p)
    return str(DEFAULT_DB_PATH)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _column_exists(conn: sqlite3.Connection, table: str, column: str) -> bool:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return any(r["name"] == column for r in rows)


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                home_city TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS trips (
                id TEXT PRIMARY KEY,
                user_id TEXT REFERENCES users(id),
                title TEXT NOT NULL,
                city TEXT NOT NULL,
                starting_area TEXT NOT NULL,
                destination_area TEXT NOT NULL,
                total_budget REAL NOT NULL,
                total_estimated_expenses REAL NOT NULL,
                budget REAL,
                total_cost REAL,
                group_size INTEGER NOT NULL,
                duration_label TEXT NOT NULL,
                request_json TEXT,
                itinerary_json TEXT NOT NULL,
                is_favorite INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT REFERENCES users(id),
                trip_id TEXT NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
                created_at TEXT NOT NULL,
                UNIQUE(user_id, trip_id)
            );

            CREATE TABLE IF NOT EXISTS geocode_cache (
                query TEXT PRIMARY KEY,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                lng REAL,
                display_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                cached_at TEXT
            );
            """
        )

        # Safe migrations for pre-existing databases
        if not _column_exists(conn, "trips", "user_id"):
            conn.execute("ALTER TABLE trips ADD COLUMN user_id TEXT REFERENCES users(id)")
        if not _column_exists(conn, "trips", "request_json"):
            conn.execute("ALTER TABLE trips ADD COLUMN request_json TEXT")
        if not _column_exists(conn, "trips", "total_cost"):
            conn.execute("ALTER TABLE trips ADD COLUMN total_cost REAL")
        if not _column_exists(conn, "trips", "budget"):
            conn.execute("ALTER TABLE trips ADD COLUMN budget REAL")
        if not _column_exists(conn, "favorites", "user_id"):
            conn.execute("ALTER TABLE favorites ADD COLUMN user_id TEXT REFERENCES users(id)")
        if not _column_exists(conn, "geocode_cache", "lng"):
            conn.execute("ALTER TABLE geocode_cache ADD COLUMN lng REAL")
        if not _column_exists(conn, "geocode_cache", "cached_at"):
            conn.execute("ALTER TABLE geocode_cache ADD COLUMN cached_at TEXT")

        conn.commit()
    finally:
        conn.close()


# --- User Operations ---

def create_user(user_id: str, full_name: str, email: str, password_hash: str, home_city: Optional[str]) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    norm_email = email.strip().lower()
    clean_city = home_city.strip() if home_city and home_city.strip() else None
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO users (id, full_name, email, password_hash, home_city, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, full_name.strip(), norm_email, password_hash, clean_city, now),
        )
        conn.commit()
        return {
            "id": user_id,
            "full_name": full_name.strip(),
            "email": norm_email,
            "home_city": clean_city,
            "created_at": now,
        }
    finally:
        conn.close()


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, full_name, email, password_hash, home_city, created_at FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, full_name, email, home_city, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_user_profile(user_id: str, home_city: Optional[str], full_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        user = get_user_by_id(user_id)
        if not user:
            return None
        new_name = full_name.strip() if full_name and full_name.strip() else user["full_name"]
        new_city = home_city.strip() if home_city and home_city.strip() else None
        conn.execute(
            "UPDATE users SET full_name = ?, home_city = ? WHERE id = ?",
            (new_name, new_city, user_id),
        )
        conn.commit()
        return get_user_by_id(user_id)
    finally:
        conn.close()


def count_user_favorites(user_id: str) -> int:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM favorites WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        return int(row["cnt"]) if row else 0
    finally:
        conn.close()


# --- Trip & Favorites Operations ---

def save_trip(itinerary: Dict[str, Any], user_id: Optional[str] = None) -> None:
    now = datetime.now(timezone.utc).isoformat()
    created_at = itinerary.get("created_at") or now
    itinerary["created_at"] = created_at
    conn = get_connection()
    try:
        # Preserve existing owner if updating
        existing = conn.execute("SELECT user_id FROM trips WHERE id = ?", (itinerary["trip_id"],)).fetchone()
        owner_id = user_id if user_id is not None else (existing["user_id"] if existing else None)
        conn.execute(
            """
            INSERT INTO trips (
                id, user_id, title, city, starting_area, destination_area,
                total_budget, total_estimated_expenses, budget, total_cost,
                group_size, duration_label, request_json, itinerary_json,
                is_favorite, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                user_id = COALESCE(excluded.user_id, trips.user_id),
                title = excluded.title,
                city = excluded.city,
                starting_area = excluded.starting_area,
                destination_area = excluded.destination_area,
                total_budget = excluded.total_budget,
                total_estimated_expenses = excluded.total_estimated_expenses,
                budget = excluded.budget,
                total_cost = excluded.total_cost,
                group_size = excluded.group_size,
                duration_label = excluded.duration_label,
                request_json = excluded.request_json,
                itinerary_json = excluded.itinerary_json,
                updated_at = excluded.updated_at
            """,
            (
                itinerary["trip_id"],
                owner_id,
                itinerary["title"],
                itinerary["city"],
                itinerary["starting_area"],
                itinerary["destination_area"],
                float(itinerary["budget"]["total_budget"]),
                float(itinerary["budget"]["total_estimated_expenses"]),
                float(itinerary["budget"]["total_budget"]),
                float(itinerary["budget"]["total_estimated_expenses"]),
                int(itinerary["group_size"]),
                itinerary["duration_label"],
                json.dumps(itinerary.get("request_payload", {})),
                json.dumps(itinerary),
                1 if itinerary.get("is_favorite") else 0,
                created_at,
                now,
            ),
        )
        conn.commit()
    finally:
        conn.close()


def is_trip_favorited_by_user(trip_id: str, user_id: Optional[str]) -> bool:
    if not user_id:
        return False
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT 1 FROM favorites WHERE user_id = ? AND trip_id = ?",
            (user_id, trip_id),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def get_trip(trip_id: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT itinerary_json, user_id, created_at FROM trips WHERE id = ?",
            (trip_id,),
        ).fetchone()
        if not row:
            return None
        data = json.loads(row["itinerary_json"])
        data["is_favorite"] = is_trip_favorited_by_user(trip_id, user_id)
        data["created_at"] = row["created_at"]
        return data
    finally:
        conn.close()


def set_user_trip_favorite(trip_id: str, user_id: str, is_favorite: bool) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        trip_row = conn.execute("SELECT id, user_id FROM trips WHERE id = ?", (trip_id,)).fetchone()
        if not trip_row:
            return None
        now = datetime.now(timezone.utc).isoformat()
        if is_favorite:
            if trip_row["user_id"] is None:
                conn.execute("UPDATE trips SET user_id = ? WHERE id = ?", (user_id, trip_id))
            conn.execute(
                """
                INSERT INTO favorites (user_id, trip_id, created_at)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, trip_id) DO NOTHING
                """,
                (user_id, trip_id, now),
            )
        else:
            conn.execute(
                "DELETE FROM favorites WHERE user_id = ? AND trip_id = ?",
                (user_id, trip_id),
            )
        conn.commit()
    finally:
        conn.close()
    return get_trip(trip_id, user_id=user_id)


def list_user_favorites(user_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT t.id, t.title, t.city, t.starting_area, t.destination_area,
                   t.total_budget, t.total_estimated_expenses, t.group_size,
                   t.duration_label, t.created_at
            FROM favorites f
            JOIN trips t ON t.id = f.trip_id
            WHERE f.user_id = ?
            ORDER BY f.created_at DESC
            LIMIT 50
            """,
            (user_id,),
        ).fetchall()
        return [
            {
                "trip_id": r["id"],
                "title": r["title"],
                "city": r["city"],
                "starting_area": r["starting_area"],
                "destination_area": r["destination_area"],
                "total_budget": r["total_budget"],
                "total_estimated_expenses": r["total_estimated_expenses"],
                "group_size": r["group_size"],
                "duration_label": r["duration_label"],
                "is_favorite": True,
                "created_at": r["created_at"],
            }
            for r in rows
        ]
    finally:
        conn.close()


def delete_trip(trip_id: str, user_id: Optional[str] = None) -> bool:
    conn = get_connection()
    try:
        if user_id:
            cur = conn.execute("DELETE FROM trips WHERE id = ? AND (user_id = ? OR user_id IS NULL)", (trip_id, user_id))
        else:
            cur = conn.execute("DELETE FROM trips WHERE id = ?", (trip_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_cached_geo(query: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT lat, COALESCE(lng, lon) AS lon, display_name FROM geocode_cache WHERE query = ?",
            (query.strip().lower(),),
        ).fetchone()
        if not row:
            return None
        return {"lat": row["lat"], "lon": row["lon"], "display_name": row["display_name"]}
    finally:
        conn.close()


def set_cached_geo(query: str, lat: float, lon: float, display_name: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO geocode_cache (query, lat, lon, lng, display_name, created_at, cached_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(query) DO UPDATE SET
                lat = excluded.lat,
                lon = excluded.lon,
                lng = excluded.lng,
                display_name = excluded.display_name,
                created_at = excluded.created_at,
                cached_at = excluded.cached_at
            """,
            (query.strip().lower(), lat, lon, lon, display_name, now, now),
        )
        conn.commit()
    finally:
        conn.close()
