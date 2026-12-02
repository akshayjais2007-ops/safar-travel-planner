from __future__ import annotations

import uuid
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .auth import (
    clear_session_cookie,
    create_access_token,
    get_current_user,
    get_optional_user,
    hash_password,
    set_session_cookie,
    verify_password,
)
from .database import (
    count_user_favorites,
    create_user,
    delete_trip,
    get_trip,
    get_user_by_email,
    init_db,
    list_user_favorites,
    set_user_trip_favorite,
    update_user_profile,
)
from .models import (
    FavoriteToggleRequest,
    ItineraryResponse,
    LoginRequest,
    PlanRebudgetBody,
    PlanSwapBody,
    ProfileUpdateRequest,
    RebudgetRequest,
    RescueRequest,
    SavedTripSummary,
    SignupRequest,
    SwapStopRequest,
    TripRequest,
    UserProfile,
)
from .planner_service import (
    generate_itinerary,
    rebudget_existing_trip,
    rescue_trip_budget,
    swap_stop_in_trip,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"

init_db()

app = FastAPI(
    title="SAFAR – Smart Travel Planner API",
    version="1.1.0",
    description="AI-powered Indian day-trip planning engine with rupee math verification, transit feasibility & user accounts.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _format_user_profile(user: Dict[str, object]) -> UserProfile:
    uid = str(user["id"])
    return UserProfile(
        id=uid,
        full_name=str(user["full_name"]),
        email=str(user["email"]),
        home_city=user.get("home_city"),  # type: ignore[arg-type]
        saved_count=count_user_favorites(uid),
        created_at=str(user["created_at"]),
    )


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "service": "SAFAR"}


# --- Auth Endpoints ---

@app.post("/api/auth/signup", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
async def signup(body: SignupRequest, response: Response) -> UserProfile:
    existing = get_user_by_email(body.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists. Please log in instead.",
        )

    user_id = f"usr-{uuid.uuid4().hex[:12]}"
    pw_hash = hash_password(body.password)
    user = create_user(
        user_id=user_id,
        full_name=body.full_name,
        email=body.email,
        password_hash=pw_hash,
        home_city=body.home_city,
    )
    token = create_access_token(user_id=user["id"], email=user["email"])
    set_session_cookie(response, token)
    return _format_user_profile(user)


@app.post("/api/auth/login", response_model=UserProfile)
async def login(body: LoginRequest, response: Response) -> UserProfile:
    user = get_user_by_email(body.email)
    if not user or not verify_password(body.password, str(user["password_hash"])):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password. Please check your credentials and try again.",
        )
    token = create_access_token(user_id=str(user["id"]), email=str(user["email"]))
    set_session_cookie(response, token)
    return _format_user_profile(user)


@app.post("/api/auth/logout")
async def logout(response: Response) -> dict:
    clear_session_cookie(response)
    return {"logged_out": True}


@app.get("/api/auth/me", response_model=UserProfile)
async def auth_me(current_user: Dict[str, object] = Depends(get_current_user)) -> UserProfile:
    return _format_user_profile(current_user)


@app.put("/api/auth/profile", response_model=UserProfile)
@app.patch("/api/auth/me", response_model=UserProfile)
async def update_me(
    body: ProfileUpdateRequest,
    current_user: Dict[str, object] = Depends(get_current_user),
) -> UserProfile:
    updated = update_user_profile(
        user_id=str(current_user["id"]),
        home_city=body.home_city,
        full_name=body.full_name,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="User not found")
    return _format_user_profile(updated)


# --- Planner Endpoints ---

@app.post("/api/plan", response_model=ItineraryResponse)
async def create_plan(
    req: TripRequest,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> ItineraryResponse:
    uid = str(current_user["id"]) if current_user else None
    return await generate_itinerary(req, user_id=uid)


@app.post("/api/plan/{trip_id}/swap", response_model=ItineraryResponse)
async def plan_swap_or_rescue(
    trip_id: str,
    body: PlanSwapBody,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> ItineraryResponse:
    uid = str(current_user["id"]) if current_user else None
    if body.action_type:
        res = await rescue_trip_budget(
            trip_id,
            body.action_type,
            body.target_stop_order or body.stop_order,
            user_id=uid,
        )
    elif body.stop_order is not None:
        res = await swap_stop_in_trip(trip_id, body.stop_order, body.preference_hint, user_id=uid)
    else:
        raise HTTPException(status_code=422, detail="Provide stop_order or action_type.")
    if not res:
        raise HTTPException(status_code=404, detail="Trip or stop not found")
    return res


@app.post("/api/plan/{trip_id}/rebudget", response_model=ItineraryResponse)
async def plan_rebudget(
    trip_id: str,
    body: PlanRebudgetBody,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> ItineraryResponse:
    target_budget = body.new_budget if body.new_budget is not None else body.budget
    if target_budget is None:
        raise HTTPException(status_code=422, detail="Provide new_budget or budget.")
    uid = str(current_user["id"]) if current_user else None
    res = await rebudget_existing_trip(trip_id, target_budget, user_id=uid)
    if not res:
        raise HTTPException(status_code=404, detail="Trip not found")
    return res


@app.post("/api/swap-stop", response_model=ItineraryResponse)
async def swap_stop(
    req: SwapStopRequest,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> ItineraryResponse:
    uid = str(current_user["id"]) if current_user else None
    res = await swap_stop_in_trip(req.trip_id, req.stop_order, req.preference_hint, user_id=uid)
    if not res:
        raise HTTPException(status_code=404, detail="Trip or stop not found")
    return res


@app.post("/api/rescue-budget", response_model=ItineraryResponse)
async def rescue_budget(
    req: RescueRequest,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> ItineraryResponse:
    uid = str(current_user["id"]) if current_user else None
    res = await rescue_trip_budget(req.trip_id, req.action_type, req.target_stop_order, user_id=uid)
    if not res:
        raise HTTPException(status_code=404, detail="Trip not found")
    return res


@app.post("/api/rebudget", response_model=ItineraryResponse)
async def rebudget(
    req: RebudgetRequest,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> ItineraryResponse:
    uid = str(current_user["id"]) if current_user else None
    res = await rebudget_existing_trip(req.trip_id, req.new_budget, user_id=uid)
    if not res:
        raise HTTPException(status_code=404, detail="Trip not found")
    return res


# --- Favorites & Trips ---

@app.get("/api/favorites", response_model=List[SavedTripSummary])
async def get_favorites(current_user: Dict[str, object] = Depends(get_current_user)) -> List[dict]:
    return list_user_favorites(str(current_user["id"]))


@app.get("/api/trips", response_model=List[SavedTripSummary])
async def get_saved_trips(
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> List[dict]:
    if not current_user:
        return []
    return list_user_favorites(str(current_user["id"]))


@app.get("/api/trips/{trip_id}", response_model=ItineraryResponse)
async def get_single_trip(
    trip_id: str,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> dict:
    uid = str(current_user["id"]) if current_user else None
    trip = get_trip(trip_id, user_id=uid)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@app.post("/api/trips/{trip_id}/favorite", response_model=ItineraryResponse)
@app.patch("/api/trips/{trip_id}/favorite", response_model=ItineraryResponse)
async def toggle_favorite(
    trip_id: str,
    body: Optional[FavoriteToggleRequest] = None,
    current_user: Dict[str, object] = Depends(get_current_user),
) -> dict:
    desired = body.is_favorite if body is not None else True
    trip = set_user_trip_favorite(trip_id, str(current_user["id"]), desired)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@app.delete("/api/trips/{trip_id}/favorite", response_model=ItineraryResponse)
async def remove_favorite(
    trip_id: str,
    current_user: Dict[str, object] = Depends(get_current_user),
) -> dict:
    trip = set_user_trip_favorite(trip_id, str(current_user["id"]), False)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@app.delete("/api/trips/{trip_id}")
async def remove_trip(
    trip_id: str,
    current_user: Optional[Dict[str, object]] = Depends(get_optional_user),
) -> dict:
    uid = str(current_user["id"]) if current_user else None
    deleted = delete_trip(trip_id, user_id=uid)
    if not deleted:
        raise HTTPException(status_code=404, detail="Trip not found")
    return {"deleted": True, "trip_id": trip_id}


DIST_DIR = FRONTEND_DIR / "dist"


def _resolve_spa_index() -> Path:
    dist_index = DIST_DIR / "index.html"
    if dist_index.exists():
        return dist_index
    return FRONTEND_DIR / "index.html"


# Mount built Vite frontend assets when available
if (DIST_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="dist_assets")
elif (FRONTEND_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

if (DIST_DIR / "images").exists():
    app.mount("/images", StaticFiles(directory=DIST_DIR / "images"), name="dist_images")
elif (FRONTEND_DIR / "public" / "images").exists():
    app.mount("/images", StaticFiles(directory=FRONTEND_DIR / "public" / "images"), name="public_images")


@app.get("/")
@app.get("/login")
@app.get("/signup")
@app.get("/trip/{trip_id}")
async def serve_index(trip_id: Optional[str] = None) -> FileResponse:
    return FileResponse(_resolve_spa_index())


@app.get("/{full_path:path}")
async def serve_spa_fallback(full_path: str) -> FileResponse:
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    if DIST_DIR.exists():
        candidate = (DIST_DIR / full_path).resolve()
        if candidate.is_file() and str(candidate).startswith(str(DIST_DIR.resolve())):
            return FileResponse(candidate)
    return FileResponse(_resolve_spa_index())
