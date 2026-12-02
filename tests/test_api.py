from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from backend.main import app


def test_health_and_spa_routes():
    client = TestClient(app)
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    for path in ["/", "/login", "/signup", "/trip/safar-demo123"]:
        page = client.get(path)
        assert page.status_code == 200
        assert "SAFAR" in page.text


def test_delhi_group_of_4_budget_3000_math_and_no_zero_meals():
    client = TestClient(app)
    payload = {
        "total_budget": 3000,
        "city": "Delhi",
        "starting_area": "Hauz Khas",
        "destination_area": "Old Delhi & Connaught Place",
        "explore_nearby": False,
        "interests": ["Food exploration", "Historical places", "Shopping"],
        "group_size": 4,
        "duration_type": "full_day",
        "transit_preferences": ["Walking", "Metro", "Auto-rickshaw"],
    }
    res = client.post("/api/plan", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert len(data["stops"]) == 7
    assert data["is_fallback"] is True
    assert data["over_budget"] == data["budget"]["is_over_budget"]
    b = data["budget"]

    expected_total = round(
        b["breakfast"]
        + b["lunch"]
        + b["dinner"]
        + b["snacks"]
        + b["entry_tickets"]
        + b["activity_charges"]
        + b["shopping_allowance"]
        + b["total_transportation"],
        2,
    )
    assert abs(b["total_estimated_expenses"] - expected_total) < 0.05
    assert abs(b["cost_per_person"] - round(expected_total / 4, 2)) < 0.05
    assert abs(b["budget_remaining"] - round(3000 - expected_total, 2)) < 0.05
    assert b["total_transportation"] > 0

    for stop in data["stops"]:
        if stop["category"] in {"Breakfast", "Lunch", "Dinner", "Snacks"}:
            assert stop["food_cost_per_person"] > 0
            assert stop["food_cost_group"] > 0
        leg = stop["transit_from_prev"]
        if leg["mode"] == "Walking":
            assert leg["distance_km"] <= 2.0

    client.delete(f"/api/trips/{data['trip_id']}")


def test_tight_500_budget_udaipur_rejects_metro_and_restful_swap_rebudget():
    client = TestClient(app)
    payload = {
        "total_budget": 500,
        "city": "Udaipur",
        "starting_area": "Fateh Sagar",
        "destination_area": "Old City",
        "explore_nearby": False,
        "interests": ["Historical places", "Food exploration"],
        "group_size": 2,
        "duration_type": "half_day",
        "transit_preferences": ["Metro", "Walking"],
    }
    res = client.post("/api/plan", json=payload)
    assert res.status_code == 200
    data = res.json()

    for stop in data["stops"]:
        assert stop["transit_from_prev"]["mode"] != "Metro"
        if stop["transit_from_prev"]["mode"] == "Walking":
            assert stop["transit_from_prev"]["distance_km"] <= 2.0
    assert data["return_journey"]["mode"] != "Metro"
    assert any("Metro" in note for note in data["planner_notes"])

    assert data["over_budget"] is True
    assert data["budget"]["is_over_budget"] is True
    assert len(data["cheaper_alternatives"]) >= 1

    trip_id = data["trip_id"]
    swap_res = client.post(f"/api/plan/{trip_id}/swap", json={"stop_order": 2})
    assert swap_res.status_code == 200

    rescue_res = client.post(f"/api/plan/{trip_id}/swap", json={"action_type": "full_rescue"})
    assert rescue_res.status_code == 200
    assert rescue_res.json()["budget"]["total_estimated_expenses"] <= data["budget"]["total_estimated_expenses"]

    rebudget_res = client.post(f"/api/plan/{trip_id}/rebudget", json={"new_budget": 2500})
    assert rebudget_res.status_code == 200
    assert rebudget_res.json()["budget"]["is_over_budget"] is False
    assert rebudget_res.json()["over_budget"] is False

    fetch_res = client.get(f"/api/trips/{trip_id}")
    assert fetch_res.status_code == 200
    assert fetch_res.json()["trip_id"] == trip_id

    assert client.delete(f"/api/trips/{trip_id}").status_code == 200


def test_pondicherry_and_variation_seed():
    client = TestClient(app)
    base_payload = {
        "total_budget": 2000,
        "city": "Pondicherry",
        "starting_area": "White Town",
        "explore_nearby": True,
        "interests": ["Food exploration", "Historical places"],
        "group_size": 1,
        "duration_type": "half_day",
        "transit_preferences": ["Walking", "Metro", "Auto-rickshaw"],
    }
    r1 = client.post("/api/plan", json=base_payload)
    assert r1.status_code == 200
    d1 = r1.json()
    for s in d1["stops"]:
        assert s["transit_from_prev"]["mode"] != "Metro"

    r2 = client.post("/api/plan", json={**base_payload, "variation_seed": 1})
    assert r2.status_code == 200
    d2 = r2.json()
    assert [s["name"] for s in d1["stops"]] != [s["name"] for s in d2["stops"]]

    client.delete(f"/api/trips/{d1['trip_id']}")
    client.delete(f"/api/trips/{d2['trip_id']}")


def test_auth_signup_profile_favorites_delete_logout_login():
    client = TestClient(app)
    email = f"traveller_{uuid.uuid4().hex[:8]}@example.com"

    # Short password rejected
    bad_pw = client.post(
        "/api/auth/signup",
        json={"full_name": "Rhea Sen", "email": email, "password": "short"},
    )
    assert bad_pw.status_code == 422

    # Sign up succeeds & sets session cookie
    signup_res = client.post(
        "/api/auth/signup",
        json={"full_name": "Rhea Sen", "email": email, "password": "SafarPassword123", "home_city": "Jaipur"},
    )
    assert signup_res.status_code == 201
    user = signup_res.json()
    assert user["email"] == email
    assert user["home_city"] == "Jaipur"

    # Duplicate email returns 409
    dup_res = client.post(
        "/api/auth/signup",
        json={"full_name": "Rhea Sen", "email": email, "password": "SafarPassword123"},
    )
    assert dup_res.status_code == 409

    # /api/auth/me & PUT /api/auth/profile persist changes
    me_res = client.get("/api/auth/me")
    assert me_res.status_code == 200
    assert me_res.json()["id"] == user["id"]

    prof_res = client.put("/api/auth/profile", json={"full_name": "Rhea Sen", "home_city": "Bengaluru"})
    assert prof_res.status_code == 200
    assert prof_res.json()["home_city"] == "Bengaluru"

    # Plan a trip & save favorite
    plan_res = client.post(
        "/api/plan",
        json={
            "total_budget": 2000,
            "city": "Jaipur",
            "starting_area": "C-Scheme",
            "destination_area": "Walled City",
            "group_size": 2,
            "duration_type": "half_day",
            "interests": ["Historical places"],
            "transit_preferences": ["Auto-rickshaw", "Walking"],
        },
    )
    assert plan_res.status_code == 200
    trip_id = plan_res.json()["trip_id"]

    fav_res = client.post(f"/api/trips/{trip_id}/favorite", json={"is_favorite": True})
    assert fav_res.status_code == 200
    assert fav_res.json()["is_favorite"] is True

    fav_list = client.get("/api/favorites")
    assert fav_list.status_code == 200
    assert any(t["trip_id"] == trip_id for t in fav_list.json())

    # DELETE favorite removes it cleanly, then re-favorite for login check
    unfav_res = client.delete(f"/api/trips/{trip_id}/favorite")
    assert unfav_res.status_code == 200
    assert unfav_res.json()["is_favorite"] is False
    assert not any(t["trip_id"] == trip_id for t in client.get("/api/favorites").json())

    assert client.post(f"/api/trips/{trip_id}/favorite", json={"is_favorite": True}).status_code == 200

    # Log out -> private favorites become inaccessible
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/favorites").status_code == 401
    assert client.get("/api/trips").json() == []
    assert client.post(f"/api/trips/{trip_id}/favorite", json={"is_favorite": True}).status_code == 401

    # Invalid password login fails cleanly
    wrong_pw = client.post("/api/auth/login", json={"email": email, "password": "WrongPassword!"})
    assert wrong_pw.status_code == 401

    # Valid login restores session and saved trips reappear
    login_res = client.post("/api/auth/login", json={"email": email, "password": "SafarPassword123"})
    assert login_res.status_code == 200
    assert login_res.json()["saved_count"] >= 1
    assert login_res.json()["home_city"] == "Bengaluru"

    fav_list_after = client.get("/api/favorites")
    assert fav_list_after.status_code == 200
    assert any(t["trip_id"] == trip_id for t in fav_list_after.json())

    # Cleanup
    assert client.delete(f"/api/trips/{trip_id}").status_code == 200
