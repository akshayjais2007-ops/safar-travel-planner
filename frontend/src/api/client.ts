import type {
  ItineraryResponse,
  SavedTripSummary,
  TripRequest,
  UserProfile,
} from '../types/safar';

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers || {}),
    },
    ...init,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data?.detail === 'string') {
        message = data.detail;
      } else if (Array.isArray(data?.detail) && data.detail[0]?.msg) {
        message = data.detail[0].msg;
      }
    } catch {
      // ignore non-json error bodies
    }
    const err = new Error(message) as Error & { status?: number };
    err.status = res.status;
    throw err;
  }

  return res.json() as Promise<T>;
}

export const api = {
  // Planner
  planTrip: (payload: TripRequest) =>
    requestJson<ItineraryResponse>('/api/plan', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  swapStop: (tripId: string, stopOrder: number, preferenceHint?: string) =>
    requestJson<ItineraryResponse>(`/api/plan/${encodeURIComponent(tripId)}/swap`, {
      method: 'POST',
      body: JSON.stringify({
        stop_order: stopOrder,
        preference_hint: preferenceHint,
      }),
    }),

  rescueBudget: (
    tripId: string,
    actionType: 'cheaper_dining' | 'cheaper_transit' | 'swap_paid_stop' | 'full_rescue',
    targetStopOrder?: number | null
  ) =>
    requestJson<ItineraryResponse>(`/api/plan/${encodeURIComponent(tripId)}/swap`, {
      method: 'POST',
      body: JSON.stringify({
        action_type: actionType,
        target_stop_order: targetStopOrder ?? null,
      }),
    }),

  rebudgetTrip: (tripId: string, newBudget: number) =>
    requestJson<ItineraryResponse>(`/api/plan/${encodeURIComponent(tripId)}/rebudget`, {
      method: 'POST',
      body: JSON.stringify({ new_budget: newBudget }),
    }),

  getTrip: (tripId: string) =>
    requestJson<ItineraryResponse>(`/api/trips/${encodeURIComponent(tripId)}`),

  toggleFavorite: (tripId: string, isFavorite: boolean) =>
    requestJson<ItineraryResponse>(`/api/trips/${encodeURIComponent(tripId)}/favorite`, {
      method: isFavorite ? 'POST' : 'DELETE',
      ...(isFavorite ? { body: JSON.stringify({ is_favorite: true }) } : {}),
    }),

  deleteTrip: (tripId: string) =>
    requestJson<{ deleted: boolean; trip_id: string }>(
      `/api/trips/${encodeURIComponent(tripId)}`,
      { method: 'DELETE' }
    ),

  // Auth & Saved Trips
  getMe: () => requestJson<UserProfile>('/api/auth/me'),

  signup: (body: {
    full_name: string;
    email: string;
    password: string;
    home_city?: string;
  }) =>
    requestJson<UserProfile>('/api/auth/signup', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  login: (body: { email: string; password: string }) =>
    requestJson<UserProfile>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  logout: () =>
    requestJson<{ logged_out: boolean }>('/api/auth/logout', {
      method: 'POST',
    }),

  updateProfile: (body: { full_name?: string; home_city?: string }) =>
    requestJson<UserProfile>('/api/auth/profile', {
      method: 'PUT',
      body: JSON.stringify(body),
    }),

  getFavorites: () => requestJson<SavedTripSummary[]>('/api/favorites'),
};
