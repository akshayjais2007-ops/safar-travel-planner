from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


class TripRequest(BaseModel):
    total_budget: float = Field(..., gt=0, description="Total group budget in INR")
    city: str = Field(..., min_length=2, max_length=80)
    starting_area: str = Field(..., min_length=2, max_length=120)
    destination_area: Optional[str] = Field(default=None, max_length=120)
    explore_nearby: bool = Field(default=False)
    interests: List[str] = Field(default_factory=lambda: ["Food exploration", "Historical places"])
    group_size: int = Field(default=1, ge=1, le=20)
    duration_type: Literal["half_day", "full_day", "custom"] = "full_day"
    custom_hours: Optional[float] = Field(default=None, ge=2.0, le=16.0)
    start_time: Optional[str] = Field(default="08:30")
    end_time: Optional[str] = Field(default="22:00")
    transit_preferences: List[str] = Field(default_factory=lambda: ["Metro", "Auto-rickshaw", "Walking"])
    variation_seed: Optional[int] = Field(default=None)


class TransitLeg(BaseModel):
    mode: str
    distance_km: float = Field(..., ge=0)
    duration_min: int = Field(..., ge=1)
    fare_group_inr: float = Field(..., ge=0)
    fare_per_person_inr: float = Field(..., ge=0)
    verification_status: Literal["VERIFIED", "ESTIMATED"] = "ESTIMATED"
    feasibility_note: Optional[str] = None


class ItineraryStop(BaseModel):
    order: int
    phase: Literal["Morning", "Afternoon", "Evening", "Night"]
    time_slot: str
    name: str
    category: str
    locality: str
    address: str
    description: str
    visit_duration_min: int = Field(..., ge=15)
    entry_cost_per_person: float = Field(default=0.0, ge=0)
    entry_cost_group: float = Field(default=0.0, ge=0)
    entry_is_free: bool = False
    food_cost_per_person: float = Field(default=0.0, ge=0)
    food_cost_group: float = Field(default=0.0, ge=0)
    activity_cost_per_person: float = Field(default=0.0, ge=0)
    activity_cost_group: float = Field(default=0.0, ge=0)
    shopping_allowance_group: float = Field(default=0.0, ge=0)
    cost_range_display: Optional[str] = None
    verification_status: Literal["VERIFIED", "ESTIMATED"] = "ESTIMATED"
    lat: float
    lon: float
    image_url: str
    transit_from_prev: TransitLeg


class ReturnJourney(BaseModel):
    from_place: str
    to_locality: str
    mode: str
    distance_km: float = Field(..., ge=0)
    duration_min: int = Field(..., ge=1)
    fare_group_inr: float = Field(..., ge=0)
    fare_per_person_inr: float = Field(..., ge=0)
    verification_status: Literal["VERIFIED", "ESTIMATED"] = "ESTIMATED"
    feasibility_note: Optional[str] = None


class BudgetBreakdown(BaseModel):
    breakfast: float = 0.0
    lunch: float = 0.0
    dinner: float = 0.0
    snacks: float = 0.0
    entry_tickets: float = 0.0
    activity_charges: float = 0.0
    shopping_allowance: float = 0.0
    total_transportation: float = 0.0
    total_estimated_expenses: float = 0.0
    total_budget: float = 0.0
    budget_remaining: float = 0.0
    cost_per_person: float = 0.0
    total_group_cost: float = 0.0
    is_over_budget: bool = False
    overage_amount: float = 0.0


class CheaperAlternative(BaseModel):
    id: str
    title: str
    description: str
    estimated_savings_inr: float
    action_type: Literal["cheaper_dining", "cheaper_transit", "swap_paid_stop"]
    target_stop_order: Optional[int] = None


class ItineraryResponse(BaseModel):
    trip_id: str
    title: str
    city: str
    starting_area: str
    destination_area: str
    group_size: int
    duration_label: str
    request_payload: TripRequest
    start_coords: Dict[str, object]
    stops: List[ItineraryStop]
    return_journey: ReturnJourney
    budget: BudgetBreakdown
    cheaper_alternatives: List[CheaperAlternative] = Field(default_factory=list)
    planner_notes: List[str] = Field(default_factory=list)
    generation_source: Literal["llm", "curated_engine"] = "curated_engine"
    is_fallback: bool = False
    over_budget: bool = False
    is_favorite: bool = False
    created_at: Optional[str] = None


class PlanSwapBody(BaseModel):
    stop_order: Optional[int] = Field(default=None, ge=1)
    preference_hint: Optional[str] = None
    action_type: Optional[Literal["cheaper_dining", "cheaper_transit", "swap_paid_stop", "full_rescue"]] = None
    target_stop_order: Optional[int] = None


class PlanRebudgetBody(BaseModel):
    new_budget: Optional[float] = Field(default=None, gt=0)
    budget: Optional[float] = Field(default=None, gt=0)


class SwapStopRequest(BaseModel):
    trip_id: str
    stop_order: int = Field(..., ge=1)
    preference_hint: Optional[str] = None


class RescueRequest(BaseModel):
    trip_id: str
    action_type: Literal["cheaper_dining", "cheaper_transit", "swap_paid_stop", "full_rescue"]
    target_stop_order: Optional[int] = None


class RebudgetRequest(BaseModel):
    trip_id: str
    new_budget: float = Field(..., gt=0)


class FavoriteToggleRequest(BaseModel):
    is_favorite: bool = True


class SavedTripSummary(BaseModel):
    trip_id: str
    title: str
    city: str
    starting_area: str
    destination_area: str
    total_budget: float
    total_estimated_expenses: float
    group_size: int
    duration_label: str
    is_favorite: bool
    created_at: str


# --- Auth Schemas ---

class SignupRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    home_city: Optional[str] = Field(default=None, max_length=80)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    home_city: Optional[str] = Field(default=None, max_length=80)


class UserProfile(BaseModel):
    id: str
    full_name: str
    email: str
    home_city: Optional[str] = None
    saved_count: int = 0
    created_at: str
