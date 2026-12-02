export type DurationType = 'half_day' | 'full_day' | 'custom';

export interface TripRequest {
  total_budget: number;
  city: string;
  starting_area: string;
  destination_area?: string;
  explore_nearby: boolean;
  interests: string[];
  group_size: number;
  duration_type: DurationType;
  custom_hours?: number;
  start_time?: string;
  end_time?: string;
  transit_preferences: string[];
  variation_seed?: number;
}

export interface TransitLeg {
  mode: string;
  distance_km: number;
  duration_min: number;
  fare_group_inr: number;
  fare_per_person_inr: number;
  verification_status: 'VERIFIED' | 'ESTIMATED';
  feasibility_note?: string | null;
}

export interface ItineraryStop {
  order: number;
  phase: 'Morning' | 'Afternoon' | 'Evening' | 'Night';
  time_slot: string;
  name: string;
  category: string;
  locality: string;
  address: string;
  description: string;
  visit_duration_min: number;
  entry_cost_per_person: number;
  entry_cost_group: number;
  entry_is_free: boolean;
  food_cost_per_person: number;
  food_cost_group: number;
  activity_cost_per_person: number;
  activity_cost_group: number;
  shopping_allowance_group: number;
  cost_range_display?: string | null;
  verification_status: 'VERIFIED' | 'ESTIMATED';
  lat: number;
  lon: number;
  image_url: string;
  transit_from_prev: TransitLeg;
}

export interface ReturnJourney {
  from_place: string;
  to_locality: string;
  mode: string;
  distance_km: number;
  duration_min: number;
  fare_group_inr: number;
  fare_per_person_inr: number;
  verification_status: 'VERIFIED' | 'ESTIMATED';
  feasibility_note?: string | null;
}

export interface BudgetBreakdown {
  breakfast: number;
  lunch: number;
  dinner: number;
  snacks: number;
  entry_tickets: number;
  activity_charges: number;
  shopping_allowance: number;
  total_transportation: number;
  total_estimated_expenses: number;
  total_budget: number;
  budget_remaining: number;
  cost_per_person: number;
  total_group_cost: number;
  is_over_budget: boolean;
  overage_amount: number;
}

export interface CheaperAlternative {
  id: string;
  title: string;
  description: string;
  estimated_savings_inr: number;
  action_type: 'cheaper_dining' | 'cheaper_transit' | 'swap_paid_stop';
  target_stop_order?: number | null;
}

export interface ItineraryResponse {
  trip_id: string;
  title: string;
  city: string;
  starting_area: string;
  destination_area: string;
  group_size: number;
  duration_label: string;
  request_payload: TripRequest;
  start_coords: {
    lat: number;
    lon: number;
    label: string;
  };
  stops: ItineraryStop[];
  return_journey: ReturnJourney;
  budget: BudgetBreakdown;
  cheaper_alternatives: CheaperAlternative[];
  planner_notes: string[];
  generation_source: 'llm' | 'curated_engine';
  is_favorite: boolean;
  created_at?: string | null;
}

export interface SavedTripSummary {
  trip_id: string;
  title: string;
  city: string;
  starting_area: string;
  destination_area: string;
  total_budget: number;
  total_estimated_expenses: number;
  group_size: number;
  duration_label: string;
  is_favorite: boolean;
  created_at: string;
}

export interface UserProfile {
  id: string;
  full_name: string;
  email: string;
  home_city?: string | null;
  saved_count: number;
  created_at: string;
}

export interface CircuitItem {
  id: string;
  city: string;
  title: string;
  locality: string;
  startingArea: string;
  budget: number;
  budgetTier: 'under_1000' | '1000_2000';
  durationType: DurationType;
  durationLabel: string;
  interests: string[];
  transitPreferences: string[];
  img: string;
  height: number;
  highlight: string;
}
