import React from 'react';
import { Bookmark, ExternalLink, Loader2, Trash2, Users, X } from 'lucide-react';
import type { SavedTripSummary, UserProfile } from '../types/safar';

interface SavedTripsDrawerProps {
  open: boolean;
  user: UserProfile | null;
  trips: SavedTripSummary[];
  loading: boolean;
  onClose: () => void;
  onLoadTrip: (tripId: string) => Promise<void>;
  onDeleteTrip: (tripId: string) => Promise<void>;
  onOpenAuth: () => void;
}

export const SavedTripsDrawer: React.FC<SavedTripsDrawerProps> = ({
  open,
  user,
  trips,
  loading,
  onClose,
  onLoadTrip,
  onDeleteTrip,
  onOpenAuth,
}) => {
  if (!open) return null;

  return (
    <div className="no-print fixed inset-0 z-50 flex justify-end bg-[#0F071A]/60 backdrop-blur-sm">
      <div className="w-full max-w-md bg-[#FAFAFC] border-l border-zinc-200 h-full flex flex-col shadow-2xl">
        <div className="p-5 bg-white border-b border-zinc-200 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-[#F6F0FC] text-[#6C10BC] flex items-center justify-center">
              <Bookmark className="w-4 h-4" />
            </div>
            <h2 className="font-display font-bold text-lg text-[#14141A]">Saved Day Trips</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close saved trips drawer"
            className="w-8 h-8 rounded-full bg-zinc-100 hover:bg-[#F6F0FC] text-[#14141A] flex items-center justify-center transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {!user ? (
            <div className="vedam-card p-6 text-center space-y-4">
              <p className="font-display font-bold text-lg text-[#14141A]">
                Sign in to view saved trips
              </p>
              <p className="text-sm text-[#595053]">
                Your saved SAFAR day itineraries sync privately to your SQLite account.
              </p>
              <button
                type="button"
                onClick={() => {
                  onClose();
                  onOpenAuth();
                }}
                className="px-6 py-2.5 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white text-xs font-semibold transition-colors"
              >
                Log In / Sign Up
              </button>
            </div>
          ) : loading ? (
            <div className="flex items-center justify-center py-12 text-sm font-semibold text-[#595053] gap-2">
              <Loader2 className="w-5 h-5 animate-spin text-[#6C10BC]" />
              Loading your saved trips…
            </div>
          ) : trips.length === 0 ? (
            <div className="vedam-card p-6 text-center space-y-2">
              <p className="font-display font-bold text-lg text-[#14141A]">No saved trips yet</p>
              <p className="text-sm text-[#595053]">
                Generate an itinerary and click <strong>Save Trip</strong> to pin it here.
              </p>
            </div>
          ) : (
            trips.map((trip) => (
              <div key={trip.trip_id} className="vedam-card p-4 space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="px-2.5 py-0.5 rounded-full bg-[#F6F0FC] text-[#6C10BC] text-[11px] font-semibold">
                      {trip.city}
                    </span>
                    <h3 className="font-display font-bold text-base text-[#14141A] mt-1.5 leading-snug">
                      {trip.title}
                    </h3>
                  </div>
                  <span className="font-display font-bold text-sm px-3 py-1 rounded-full bg-[#EDE2FA] text-[#6C10BC] shrink-0 tabular-nums">
                    ₹{Math.round(trip.total_estimated_expenses).toLocaleString('en-IN')}
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-3 text-xs text-[#71717A]">
                  <span className="inline-flex items-center gap-1">
                    <Users className="w-3.5 h-3.5" />
                    {trip.group_size} pax
                  </span>
                  <span>· {trip.duration_label}</span>
                  <span>· {new Date(trip.created_at).toLocaleDateString('en-IN')}</span>
                </div>

                <div className="flex items-center gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => onLoadTrip(trip.trip_id)}
                    className="flex-1 py-2 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white text-xs font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
                  >
                    <ExternalLink className="w-3.5 h-3.5" />
                    Load Trip
                  </button>
                  <button
                    type="button"
                    onClick={() => onDeleteTrip(trip.trip_id)}
                    aria-label="Delete saved trip"
                    className="p-2 rounded-full border border-zinc-200 bg-white text-[#EF4444] hover:bg-red-50 transition-colors"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
