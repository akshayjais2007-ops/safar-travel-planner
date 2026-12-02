import React, { useEffect, useState } from 'react';
import {
  ArrowRight,
  Clock,
  Compass,
  IndianRupee,
  Loader2,
  MapPin,
  Sparkles,
  Train,
  Users,
} from 'lucide-react';
import type { DurationType, TripRequest } from '../types/safar';

const BUDGET_PRESETS = [500, 1000, 2000, 3000];

const INTEREST_OPTIONS = [
  'Adventure',
  'Cultural activities',
  'Gaming',
  'Shopping',
  'Food exploration',
  'Historical places',
  'Nature',
  'Entertainment',
  'Sports',
];

const TRANSIT_OPTIONS = [
  'Walking',
  'Metro',
  'Bus',
  'Auto-rickshaw',
  'Cab',
  'Bike',
  'Personal vehicle',
];

const LOADING_STEPS = [
  'Geocoding locality via OpenStreetMap…',
  'Calculating realistic Indian transit legs…',
  'Verifying ₹ ledger math & budget caps…',
];

interface PlannerFormProps {
  formState: TripRequest;
  onChange: (next: TripRequest) => void;
  onSubmit: (req: TripRequest) => Promise<void>;
  loading: boolean;
  error: string | null;
}

export const PlannerForm: React.FC<PlannerFormProps> = ({
  formState,
  onChange,
  onSubmit,
  loading,
  error,
}) => {
  const [stepIdx, setStepIdx] = useState(0);
  const [validationError, setValidationError] = useState<string | null>(null);

  useEffect(() => {
    if (!loading) {
      setStepIdx(0);
      return;
    }
    const id = window.setInterval(() => {
      setStepIdx((i) => (i + 1) % LOADING_STEPS.length);
    }, 1100);
    return () => window.clearInterval(id);
  }, [loading]);

  const toggleInterest = (interest: string) => {
    const exists = formState.interests.includes(interest);
    const next = exists
      ? formState.interests.filter((x) => x !== interest)
      : [...formState.interests, interest];
    onChange({ ...formState, interests: next.length ? next : [interest] });
  };

  const toggleTransit = (mode: string) => {
    const exists = formState.transit_preferences.includes(mode);
    const next = exists
      ? formState.transit_preferences.filter((x) => x !== mode)
      : [...formState.transit_preferences, mode];
    onChange({ ...formState, transit_preferences: next.length ? next : [mode] });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setValidationError(null);

    if (!formState.city.trim() || formState.city.trim().length < 2) {
      setValidationError('Please enter an Indian city (e.g. Delhi, Jaipur, Mumbai).');
      return;
    }
    if (!formState.starting_area.trim() || formState.starting_area.trim().length < 2) {
      setValidationError('Please enter your starting locality or area.');
      return;
    }
    if (!formState.total_budget || formState.total_budget < 100) {
      setValidationError('Please enter a realistic trip budget (minimum ₹100).');
      return;
    }
    if (formState.group_size < 1 || formState.group_size > 20) {
      setValidationError('Group size must be between 1 and 20 people.');
      return;
    }

    await onSubmit(formState);
  };

  return (
    <section
      id="planner"
      className="no-print bg-gradient-to-b from-[#F6F0FC] to-[#FAFAFC] py-14 lg:py-18 border-b border-zinc-200"
    >
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8 flex flex-col md:flex-row md:items-end md:justify-between gap-4">
          <div>
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#EDE2FA] text-[#6C10BC] text-xs font-semibold uppercase tracking-wider mb-3">
              <Sparkles className="w-3.5 h-3.5" />
              Interactive Trip Studio
            </span>
            <h2 className="font-display font-extrabold text-3xl sm:text-4xl text-[#14141A]">
              Plan your exact day itinerary
            </h2>
          </div>
          <p className="text-sm text-[#595053] max-w-sm">
            Every meal, ticket, and auto/metro leg is verified deterministically on the server.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="vedam-card p-6 sm:p-8 space-y-7">
          {/* Row 1: Total Budget + Group Size */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-7">
            <div className="lg:col-span-7 space-y-3">
              <label className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#595053]">
                <IndianRupee className="w-4 h-4 text-[#6C10BC]" />
                Total Group Budget (INR)
              </label>
              <div className="flex flex-wrap gap-2">
                {BUDGET_PRESETS.map((amt) => {
                  const active = Number(formState.total_budget) === amt;
                  return (
                    <button
                      key={amt}
                      type="button"
                      onClick={() => onChange({ ...formState, total_budget: amt })}
                      className={`px-4 py-2.5 rounded-full text-sm font-semibold tabular-nums transition-all ${
                        active
                          ? 'bg-[#6C10BC] text-white shadow-sm'
                          : 'bg-[#FAFAFC] border border-zinc-200 text-[#14141A] hover:border-[#6C10BC]'
                      }`}
                    >
                      ₹{amt.toLocaleString('en-IN')}
                    </button>
                  );
                })}
                <div className="relative flex-1 min-w-[140px]">
                  <span className="absolute left-4 top-1/2 -translate-y-1/2 font-semibold text-sm text-[#71717A]">
                    ₹
                  </span>
                  <input
                    type="number"
                    min={100}
                    max={100000}
                    step={50}
                    value={formState.total_budget || ''}
                    onChange={(e) =>
                      onChange({ ...formState, total_budget: Number(e.target.value) })
                    }
                    placeholder="Custom ₹"
                    className="w-full pl-8 pr-4 py-2.5 rounded-full bg-[#FAFAFC] border border-zinc-200 font-semibold text-sm tabular-nums focus:bg-white focus:outline-none focus:border-[#6C10BC]"
                  />
                </div>
              </div>
              <p className="text-xs text-[#71717A] tabular-nums">
                Per-person target:{' '}
                <span className="font-semibold text-[#14141A]">
                  ₹
                  {Math.round(
                    (formState.total_budget || 0) / Math.max(1, formState.group_size || 1)
                  ).toLocaleString('en-IN')}
                </span>{' '}
                / person
              </p>
            </div>

            <div className="lg:col-span-5 space-y-3">
              <label className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#595053]">
                <Users className="w-4 h-4 text-[#6C10BC]" />
                Number of People
              </label>
              <div className="flex flex-wrap items-center gap-1.5">
                {[1, 2, 3, 4, 5, 6, 8, 10].map((num) => (
                  <button
                    key={num}
                    type="button"
                    onClick={() => onChange({ ...formState, group_size: num })}
                    className={`w-10 h-10 rounded-full text-sm font-semibold tabular-nums transition-all ${
                      formState.group_size === num
                        ? 'bg-[#6C10BC] text-white shadow-sm'
                        : 'bg-[#FAFAFC] border border-zinc-200 text-[#14141A] hover:border-[#6C10BC]'
                    }`}
                  >
                    {num}
                  </button>
                ))}
                <input
                  type="number"
                  min={1}
                  max={20}
                  value={formState.group_size}
                  onChange={(e) =>
                    onChange({
                      ...formState,
                      group_size: Math.max(1, Math.min(20, Number(e.target.value) || 1)),
                    })
                  }
                  aria-label="Custom group size"
                  className="w-16 h-10 px-2 text-center rounded-full border border-zinc-200 bg-[#FAFAFC] font-semibold text-sm tabular-nums focus:bg-white focus:outline-none focus:border-[#6C10BC]"
                />
              </div>
            </div>
          </div>

          {/* Row 2: City, Starting Area, Preferred Destination */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5 pt-5 border-t border-zinc-100">
            <div className="space-y-2">
              <label className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-[#595053]">
                <MapPin className="w-3.5 h-3.5 text-[#6C10BC]" />
                City
              </label>
              <input
                type="text"
                value={formState.city}
                onChange={(e) => onChange({ ...formState, city: e.target.value })}
                placeholder="e.g. Delhi, Jaipur, Udaipur"
                className="w-full px-4 py-3 rounded-xl bg-[#FAFAFC] border border-zinc-200 text-sm font-medium text-[#14141A] focus:bg-white focus:outline-none focus:border-[#6C10BC]"
              />
            </div>

            <div className="space-y-2">
              <label className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-[#595053]">
                <Compass className="w-3.5 h-3.5 text-[#6C10BC]" />
                Starting Area / Locality
              </label>
              <input
                type="text"
                value={formState.starting_area}
                onChange={(e) => onChange({ ...formState, starting_area: e.target.value })}
                placeholder="e.g. Hauz Khas, C-Scheme"
                className="w-full px-4 py-3 rounded-xl bg-[#FAFAFC] border border-zinc-200 text-sm font-medium text-[#14141A] focus:bg-white focus:outline-none focus:border-[#6C10BC]"
              />
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between gap-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-[#595053]">
                  Preferred Destination
                </label>
                <label className="inline-flex items-center gap-2 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={formState.explore_nearby}
                    onChange={(e) =>
                      onChange({ ...formState, explore_nearby: e.target.checked })
                    }
                    className="sr-only"
                  />
                  <span
                    className={`w-9 h-5 rounded-full flex items-center px-0.5 transition-colors ${
                      formState.explore_nearby ? 'bg-[#6C10BC]' : 'bg-zinc-300'
                    }`}
                  >
                    <span
                      className={`w-4 h-4 rounded-full bg-white shadow-sm transition-transform ${
                        formState.explore_nearby ? 'translate-x-4' : 'translate-x-0'
                      }`}
                    />
                  </span>
                  <span className="text-xs font-semibold text-[#595053]">Nearby</span>
                </label>
              </div>
              <input
                type="text"
                disabled={formState.explore_nearby}
                value={
                  formState.explore_nearby
                    ? `Around ${formState.starting_area || 'starting locality'}`
                    : formState.destination_area || ''
                }
                onChange={(e) =>
                  onChange({ ...formState, destination_area: e.target.value })
                }
                placeholder="e.g. Old Delhi, Walled City"
                className="w-full px-4 py-3 rounded-xl bg-[#FAFAFC] border border-zinc-200 text-sm font-medium text-[#14141A] focus:bg-white focus:outline-none focus:border-[#6C10BC] disabled:opacity-60"
              />
              <p className="text-[11px] text-[#71717A]">
                Toggle &ldquo;Nearby&rdquo; to explore places around your starting locality.
              </p>
            </div>
          </div>

          {/* Row 3: Trip Duration */}
          <div className="space-y-3 pt-5 border-t border-zinc-100">
            <label className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-[#595053]">
              <Clock className="w-3.5 h-3.5 text-[#6C10BC]" />
              Trip Duration
            </label>
            <div className="flex flex-wrap items-center gap-2.5">
              {(
                [
                  { id: 'half_day', label: 'Half Day (4–5 hrs)' },
                  { id: 'full_day', label: 'Full Day (10–12 hrs)' },
                  { id: 'custom', label: 'Custom Duration' },
                ] as { id: DurationType; label: string }[]
              ).map((d) => (
                <button
                  key={d.id}
                  type="button"
                  onClick={() => onChange({ ...formState, duration_type: d.id })}
                  className={`px-4 py-2.5 rounded-full text-xs sm:text-sm font-semibold transition-all ${
                    formState.duration_type === d.id
                      ? 'bg-[#6C10BC] text-white shadow-sm'
                      : 'bg-[#FAFAFC] border border-zinc-200 text-[#14141A] hover:border-[#6C10BC]'
                  }`}
                >
                  {d.label}
                </button>
              ))}

              {formState.duration_type === 'custom' && (
                <div className="flex flex-wrap items-center gap-3 bg-[#F6F0FC] px-4 py-2 rounded-2xl border border-[#EDE2FA]">
                  <label className="text-xs font-semibold text-[#14141A] flex items-center gap-2">
                    Hours:
                    <input
                      type="number"
                      min={2}
                      max={16}
                      value={formState.custom_hours || 7}
                      onChange={(e) =>
                        onChange({
                          ...formState,
                          custom_hours: Math.max(2, Math.min(16, Number(e.target.value) || 7)),
                        })
                      }
                      className="w-16 px-2.5 py-1 rounded-lg border border-zinc-200 bg-white font-semibold text-xs"
                    />
                  </label>
                  <label className="text-xs font-semibold text-[#14141A] flex items-center gap-2">
                    Start:
                    <input
                      type="time"
                      value={formState.start_time || '08:30'}
                      onChange={(e) =>
                        onChange({ ...formState, start_time: e.target.value })
                      }
                      className="px-2.5 py-1 rounded-lg border border-zinc-200 bg-white font-semibold text-xs"
                    />
                  </label>
                  <label className="text-xs font-semibold text-[#14141A] flex items-center gap-2">
                    End:
                    <input
                      type="time"
                      value={formState.end_time || '19:30'}
                      onChange={(e) =>
                        onChange({ ...formState, end_time: e.target.value })
                      }
                      className="px-2.5 py-1 rounded-lg border border-zinc-200 bg-white font-semibold text-xs"
                    />
                  </label>
                </div>
              )}
            </div>
          </div>

          {/* Row 4: Interests */}
          <div className="space-y-3 pt-5 border-t border-zinc-100">
            <label className="block text-xs font-semibold uppercase tracking-wider text-[#595053]">
              Interests (Select one or more)
            </label>
            <div className="flex flex-wrap gap-2">
              {INTEREST_OPTIONS.map((interest) => {
                const selected = formState.interests.includes(interest);
                return (
                  <button
                    key={interest}
                    type="button"
                    onClick={() => toggleInterest(interest)}
                    className={`px-3.5 py-2 rounded-full text-xs font-semibold transition-all ${
                      selected
                        ? 'bg-[#EDE2FA] text-[#6C10BC] border border-[#6C10BC]'
                        : 'bg-[#FAFAFC] border border-zinc-200 text-[#595053] hover:border-[#6C10BC]'
                    }`}
                  >
                    {interest}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Row 5: Transportation Preferences */}
          <div className="space-y-3 pt-5 border-t border-zinc-100">
            <label className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-[#595053]">
              <Train className="w-3.5 h-3.5 text-[#6C10BC]" />
              Transportation Preferences
            </label>
            <div className="flex flex-wrap gap-2">
              {TRANSIT_OPTIONS.map((mode) => {
                const selected = formState.transit_preferences.includes(mode);
                return (
                  <button
                    key={mode}
                    type="button"
                    onClick={() => toggleTransit(mode)}
                    className={`px-3.5 py-2 rounded-full text-xs font-semibold transition-all ${
                      selected
                        ? 'bg-[#6C10BC] text-white shadow-sm'
                        : 'bg-[#FAFAFC] border border-zinc-200 text-[#595053] hover:border-[#6C10BC]'
                    }`}
                  >
                    {mode}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Errors */}
          {(validationError || error) && (
            <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-sm font-medium text-[#EF4444]">
              {validationError || error}
            </div>
          )}

          {/* Submit */}
          <div className="pt-2 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <p className="text-xs text-[#71717A]">
              Walking strictly capped at 2.0 km · Operational Metro checked per city
            </p>
            <button
              type="submit"
              disabled={loading}
              className="px-8 py-3.5 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white font-semibold text-sm sm:text-base shadow-vedam inline-flex items-center justify-center gap-2.5 transition-all hover:-translate-y-0.5 disabled:opacity-80"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>{LOADING_STEPS[stepIdx]}</span>
                </>
              ) : (
                <>
                  <span>Generate My Day</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </section>
  );
};
