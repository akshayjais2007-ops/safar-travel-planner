import React, { useState } from 'react';
import {
  AlertTriangle,
  ArrowLeftRight,
  Bookmark,
  CheckCircle2,
  Clock,
  Download,
  IndianRupee,
  Loader2,
  MapPin,
  Navigation,
  RefreshCw,
  Share2,
  Sparkles,
  Utensils,
} from 'lucide-react';
import type { ItineraryResponse } from '../types/safar';
import { SafarMap } from './SafarMap';

interface ItineraryDashboardProps {
  itinerary: ItineraryResponse;
  busyAction: string | null;
  onRegenerate: () => Promise<void>;
  onSwapStop: (stopOrder: number) => Promise<void>;
  onRescueBudget: (
    actionType: 'cheaper_dining' | 'cheaper_transit' | 'swap_paid_stop' | 'full_rescue',
    targetStopOrder?: number | null
  ) => Promise<void>;
  onRebudget: (newBudget: number) => Promise<void>;
  onToggleFavorite: () => Promise<void>;
  onShare: () => Promise<void>;
}

const PHASE_BADGE: Record<string, string> = {
  Morning: 'bg-[#EDE2FA] text-[#6C10BC]',
  Afternoon: 'bg-[#F6F0FC] text-[#560C96]',
  Evening: 'bg-[#3B0764] text-white',
  Night: 'bg-[#0F071A] text-[#EDE2FA]',
};

export const ItineraryDashboard: React.FC<ItineraryDashboardProps> = ({
  itinerary,
  busyAction,
  onRegenerate,
  onSwapStop,
  onRescueBudget,
  onRebudget,
  onToggleFavorite,
  onShare,
}) => {
  const [selectedStopOrder, setSelectedStopOrder] = useState<number | null>(null);
  const [editingBudget, setEditingBudget] = useState(false);
  const [budgetDraft, setBudgetDraft] = useState<string>(
    String(Math.round(itinerary.budget.total_budget))
  );

  const b = itinerary.budget;
  const foodTotal = b.breakfast + b.lunch + b.dinner + b.snacks;
  const activityTotal = b.entry_tickets + b.activity_charges + b.shopping_allowance;
  const transportTotal = b.total_transportation;
  const denominator = Math.max(b.total_budget, b.total_estimated_expenses, 1);

  const foodPct = Math.round((foodTotal / denominator) * 100);
  const transportPct = Math.round((transportTotal / denominator) * 100);
  const activityPct = Math.round((activityTotal / denominator) * 100);
  const remainingPct = b.is_over_budget
    ? 0
    : Math.max(0, 100 - foodPct - transportPct - activityPct);

  const handleSelectStop = (order: number) => {
    setSelectedStopOrder(order);
    const card = document.getElementById(`stop-card-${order}`);
    if (card) {
      card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  };

  const handleApplyRebudget = async (e: React.FormEvent) => {
    e.preventDefault();
    const val = Number(budgetDraft);
    if (!val || val < 100) return;
    await onRebudget(val);
    setEditingBudget(false);
  };

  return (
    <section id="itinerary" className="bg-white py-14 lg:py-16 border-b border-zinc-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        {/* Header + Action Bar */}
        <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-6">
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="px-3 py-1 rounded-full bg-[#6C10BC] text-white text-xs font-semibold">
                {itinerary.city} · {itinerary.duration_label}
              </span>
              <span className="px-3 py-1 rounded-full bg-[#F6F0FC] text-[#6C10BC] text-xs font-semibold">
                {itinerary.group_size}{' '}
                {itinerary.group_size === 1 ? 'Traveller' : 'Travellers'}
              </span>
              {itinerary.generation_source === 'curated_engine' ? (
                <span className="px-3 py-1 rounded-full bg-amber-50 border border-amber-200 text-[#D97706] text-xs font-semibold">
                  DEMO ENGINE (Set LLM_API_KEY for live AI)
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-[#10B981] text-xs font-semibold">
                  <Sparkles className="w-3 h-3" />
                  LIVE AI · VERIFIED LEDGER
                </span>
              )}
            </div>

            <h2 className="font-display font-extrabold text-3xl sm:text-4xl text-[#14141A]">
              {itinerary.title}
            </h2>
            <p className="text-sm text-[#595053]">
              Start: <span className="text-[#14141A] font-semibold">{itinerary.starting_area}</span>{' '}
              → Focus:{' '}
              <span className="text-[#14141A] font-semibold">{itinerary.destination_area}</span>
            </p>
          </div>

          {/* Working Action Bar */}
          <div className="no-print flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={!!busyAction}
              onClick={onRegenerate}
              className="px-4 py-2 rounded-full border border-zinc-200 bg-white hover:border-[#6C10BC] hover:text-[#6C10BC] text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
            >
              <RefreshCw
                className={`w-3.5 h-3.5 ${busyAction === 'regenerate' ? 'animate-spin' : ''}`}
              />
              <span>Regenerate</span>
            </button>

            <button
              type="button"
              disabled={!!busyAction}
              onClick={() => onRescueBudget('cheaper_dining')}
              className="px-4 py-2 rounded-full bg-[#F6F0FC] border border-[#EDE2FA] hover:border-[#6C10BC] text-[#6C10BC] text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
            >
              <Utensils className="w-3.5 h-3.5" />
              <span>Make Dining Cheaper</span>
            </button>

            <button
              type="button"
              onClick={() => {
                setBudgetDraft(String(Math.round(b.total_budget)));
                setEditingBudget((v) => !v);
              }}
              className="px-4 py-2 rounded-full border border-zinc-200 bg-white hover:border-[#6C10BC] hover:text-[#6C10BC] text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
            >
              <IndianRupee className="w-3.5 h-3.5" />
              <span>Modify Budget</span>
            </button>

            <button
              type="button"
              disabled={!!busyAction}
              onClick={onToggleFavorite}
              className={`px-4 py-2 rounded-full text-xs font-semibold inline-flex items-center gap-1.5 transition-colors ${
                itinerary.is_favorite
                  ? 'bg-[#6C10BC] text-white'
                  : 'border border-zinc-200 bg-white hover:border-[#6C10BC] hover:text-[#6C10BC]'
              }`}
            >
              <Bookmark className={`w-3.5 h-3.5 ${itinerary.is_favorite ? 'fill-white' : ''}`} />
              <span>{itinerary.is_favorite ? 'Saved' : 'Save Trip'}</span>
            </button>

            <button
              type="button"
              onClick={onShare}
              className="px-4 py-2 rounded-full border border-zinc-200 bg-white hover:border-[#6C10BC] hover:text-[#6C10BC] text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
            >
              <Share2 className="w-3.5 h-3.5" />
              <span>Share</span>
            </button>

            <button
              type="button"
              onClick={() => window.print()}
              className="px-4 py-2 rounded-full bg-[#0F071A] hover:bg-[#3B0764] text-white text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
            >
              <Download className="w-3.5 h-3.5 text-[#EDE2FA]" />
              <span>Download PDF</span>
            </button>
          </div>
        </div>

        {/* Inline Budget Editor */}
        {editingBudget && (
          <form
            onSubmit={handleApplyRebudget}
            className="no-print p-4 rounded-2xl bg-[#F6F0FC] border border-[#EDE2FA] flex flex-wrap items-center gap-3"
          >
            <label className="text-xs font-semibold text-[#14141A]">
              New Total Budget (₹):
            </label>
            <input
              type="number"
              min={100}
              step={50}
              value={budgetDraft}
              onChange={(e) => setBudgetDraft(e.target.value)}
              className="w-36 px-3.5 py-2 rounded-full border border-zinc-200 bg-white font-semibold text-sm tabular-nums focus:outline-none focus:border-[#6C10BC]"
            />
            <button
              type="submit"
              disabled={!!busyAction}
              className="px-5 py-2 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white text-xs font-semibold transition-colors"
            >
              Recalculate Ledger
            </button>
            <button
              type="button"
              onClick={() => setEditingBudget(false)}
              className="text-xs font-semibold text-[#595053] hover:text-[#14141A] ml-1"
            >
              Cancel
            </button>
          </form>
        )}

        {/* Over-Budget Rose Red Alert & Clickable Rescue Swaps */}
        {b.is_over_budget && (
          <div className="rounded-2xl bg-red-50 border border-red-200 p-5 sm:p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div className="flex items-start gap-3">
                <div className="w-10 h-10 rounded-full bg-[#EF4444] text-white flex items-center justify-center shrink-0">
                  <AlertTriangle className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="font-display font-bold text-lg text-[#14141A]">
                    Budget Alert: Over by ₹
                    <span className="tabular-nums text-[#EF4444]">
                      {Math.round(b.overage_amount).toLocaleString('en-IN')}
                    </span>
                  </h3>
                  <p className="text-sm text-[#595053]">
                    Estimated total (₹{Math.round(b.total_estimated_expenses).toLocaleString('en-IN')})
                    exceeds your ₹{Math.round(b.total_budget).toLocaleString('en-IN')} cap. Apply a
                    one-click rescue swap:
                  </p>
                </div>
              </div>
              <button
                type="button"
                disabled={!!busyAction}
                onClick={() => onRescueBudget('full_rescue')}
                className="no-print px-5 py-2.5 rounded-full bg-[#EF4444] hover:bg-red-600 text-white text-xs font-semibold shrink-0 transition-colors"
              >
                Auto-Rescue Full Plan
              </button>
            </div>

            {itinerary.cheaper_alternatives.length > 0 && (
              <div className="no-print grid grid-cols-1 md:grid-cols-3 gap-3">
                {itinerary.cheaper_alternatives.map((alt) => (
                  <button
                    key={alt.id}
                    type="button"
                    disabled={!!busyAction}
                    onClick={() => onRescueBudget(alt.action_type, alt.target_stop_order)}
                    className="text-left p-4 rounded-xl bg-white border border-red-200 hover:border-[#6C10BC] transition-colors space-y-1.5"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-xs text-[#10B981] tabular-nums">
                        Save ~₹{Math.round(alt.estimated_savings_inr).toLocaleString('en-IN')}
                      </span>
                      <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-[#F6F0FC] text-[#6C10BC]">
                        Apply
                      </span>
                    </div>
                    <p className="font-display font-bold text-sm text-[#14141A]">{alt.title}</p>
                    <p className="text-xs text-[#71717A] leading-snug">{alt.description}</p>
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Planner Feasibility Notes */}
        {itinerary.planner_notes.length > 0 && (
          <div className="p-4 rounded-2xl bg-[#F6F0FC] border border-[#EDE2FA] space-y-1.5">
            {itinerary.planner_notes.map((note, idx) => (
              <p key={idx} className="text-xs sm:text-sm text-[#14141A] flex items-start gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#6C10BC] shrink-0 mt-0.5" />
                <span>{note}</span>
              </p>
            ))}
          </div>
        )}

        {/* Budget Ledger Card */}
        <div className="vedam-card bg-[#FAFAFC] p-6 space-y-6">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-4 rounded-xl bg-white border border-zinc-200">
              <span className="text-xs font-medium text-[#71717A]">Total Estimated Expenses</span>
              <p className="font-display font-extrabold text-2xl sm:text-3xl mt-1 text-[#14141A] tabular-nums">
                ₹{Math.round(b.total_estimated_expenses).toLocaleString('en-IN')}
              </p>
            </div>

            <div
              className={`p-4 rounded-xl border ${
                b.is_over_budget
                  ? 'bg-red-50 border-red-200 text-[#EF4444]'
                  : 'bg-emerald-50 border-emerald-200 text-[#10B981]'
              }`}
            >
              <span className="text-xs font-semibold">
                {b.is_over_budget ? 'Over Budget By' : 'Budget Remaining'}
              </span>
              <p className="font-display font-extrabold text-2xl sm:text-3xl mt-1 tabular-nums">
                ₹
                {Math.round(
                  b.is_over_budget ? b.overage_amount : b.budget_remaining
                ).toLocaleString('en-IN')}
              </p>
            </div>

            <div className="p-4 rounded-xl bg-white border border-zinc-200">
              <span className="text-xs font-medium text-[#71717A]">Cost Per Person</span>
              <p className="font-display font-extrabold text-2xl sm:text-3xl mt-1 text-[#14141A] tabular-nums">
                ₹{Math.round(b.cost_per_person).toLocaleString('en-IN')}
              </p>
            </div>

            <div className="p-4 rounded-xl bg-[#0F071A] text-white">
              <span className="text-xs font-medium text-white/70">
                Total Group Cost ({itinerary.group_size})
              </span>
              <p className="font-display font-extrabold text-2xl sm:text-3xl mt-1 text-[#EDE2FA] tabular-nums">
                ₹{Math.round(b.total_group_cost).toLocaleString('en-IN')}
              </p>
            </div>
          </div>

          {/* Segmented Bar */}
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs font-semibold text-[#595053]">
              <span>Expense Allocation</span>
              <span className="tabular-nums">
                Target Cap: ₹{Math.round(b.total_budget).toLocaleString('en-IN')}
              </span>
            </div>
            <div className="h-4 w-full rounded-full bg-white border border-zinc-200 overflow-hidden flex">
              {foodPct > 0 && (
                <div
                  className="h-full bg-[#6C10BC]"
                  style={{ width: `${foodPct}%` }}
                  title={`Food & Chai: ₹${Math.round(foodTotal)}`}
                />
              )}
              {transportPct > 0 && (
                <div
                  className="h-full bg-[#3B0764]"
                  style={{ width: `${transportPct}%` }}
                  title={`Transport: ₹${Math.round(transportTotal)}`}
                />
              )}
              {activityPct > 0 && (
                <div
                  className="h-full bg-[#A855F7]"
                  style={{ width: `${activityPct}%` }}
                  title={`Activities & Entry: ₹${Math.round(activityTotal)}`}
                />
              )}
              {b.is_over_budget ? (
                <div
                  className="h-full bg-[#EF4444] flex-1"
                  title={`Over budget by ₹${Math.round(b.overage_amount)}`}
                />
              ) : (
                remainingPct > 0 && (
                  <div
                    className="h-full bg-[#10B981]/25 flex-1"
                    title={`Remaining: ₹${Math.round(b.budget_remaining)}`}
                  />
                )
              )}
            </div>
            <div className="flex flex-wrap items-center gap-5 text-xs font-medium text-[#595053] tabular-nums">
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#6C10BC]" />
                Food (₹{Math.round(foodTotal).toLocaleString('en-IN')})
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#3B0764]" />
                Transport (₹{Math.round(transportTotal).toLocaleString('en-IN')})
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#A855F7]" />
                Activities &amp; Entry (₹{Math.round(activityTotal).toLocaleString('en-IN')})
              </span>
              {b.is_over_budget && (
                <span className="inline-flex items-center gap-1.5 text-[#EF4444] font-semibold">
                  <span className="w-2.5 h-2.5 rounded-full bg-[#EF4444]" />
                  Overage (₹{Math.round(b.overage_amount).toLocaleString('en-IN')})
                </span>
              )}
            </div>
          </div>

          {/* Itemized Category Ledger */}
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-2.5 pt-3 border-t border-zinc-200">
            {[
              { label: 'Breakfast', val: b.breakfast },
              { label: 'Lunch', val: b.lunch },
              { label: 'Dinner', val: b.dinner },
              { label: 'Snacks', val: b.snacks },
              { label: 'Entry Tickets', val: b.entry_tickets },
              { label: 'Activities', val: b.activity_charges },
              { label: 'Shopping', val: b.shopping_allowance },
              { label: 'Transport', val: b.total_transportation },
            ].map((row) => (
              <div
                key={row.label}
                className="px-3 py-2.5 rounded-xl bg-white border border-zinc-200"
              >
                <span className="block text-[11px] font-medium text-[#71717A]">
                  {row.label}
                </span>
                <span className="font-display font-bold text-sm text-[#14141A] tabular-nums">
                  ₹{Math.round(row.val).toLocaleString('en-IN')}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Main Workspace: Itinerary Stops (Left) + Sticky Leaflet Map (Right) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-7 space-y-5">
            {itinerary.stops.map((stop) => {
              const isSelected = selectedStopOrder === stop.order;
              const isSwapping = busyAction === `swap-${stop.order}`;
              return (
                <div
                  key={stop.order}
                  id={`stop-card-${stop.order}`}
                  onClick={() => setSelectedStopOrder(stop.order)}
                  className={`print-break-inside-avoid vedam-card cursor-pointer overflow-hidden ${
                    isSelected ? 'border-[#6C10BC] ring-2 ring-[#6C10BC]/25' : ''
                  }`}
                >
                  {/* Transit Leg Strip */}
                  <div className="px-4 py-2.5 bg-[#FAFAFC] border-b border-zinc-200 flex flex-wrap items-center justify-between gap-2 text-xs">
                    <div className="flex items-center gap-2 font-medium text-[#14141A]">
                      <Navigation className="w-3.5 h-3.5 text-[#6C10BC]" />
                      <span>
                        {stop.order === 1 ? 'From Start' : `From Stop 0${stop.order - 1}`} via{' '}
                        <strong className="text-[#6C10BC]">{stop.transit_from_prev.mode}</strong>
                      </span>
                      <span className="text-[#71717A] tabular-nums">
                        · {stop.transit_from_prev.distance_km} km ·{' '}
                        {stop.transit_from_prev.duration_min} min
                      </span>
                    </div>
                    <span className="px-2.5 py-0.5 rounded-full bg-white border border-zinc-200 font-semibold text-[#14141A] tabular-nums">
                      {stop.transit_from_prev.fare_group_inr === 0
                        ? '₹0 (Walk)'
                        : `₹${Math.round(stop.transit_from_prev.fare_group_inr).toLocaleString('en-IN')} group`}
                    </span>
                  </div>

                  {stop.transit_from_prev.feasibility_note && (
                    <div className="px-4 py-1.5 bg-[#F6F0FC] border-b border-[#EDE2FA] text-[11px] font-medium text-[#560C96]">
                      {stop.transit_from_prev.feasibility_note}
                    </div>
                  )}

                  <div className="p-4 sm:p-5 flex flex-col sm:flex-row gap-4">
                    <div className="sm:w-36 sm:h-36 h-44 rounded-xl overflow-hidden shrink-0 border border-zinc-200 bg-zinc-100">
                      <img
                        src={stop.image_url}
                        alt={stop.name}
                        className="w-full h-full object-cover"
                        onError={(e) => {
                          (e.currentTarget as HTMLImageElement).src = '/images/stage2-haveli.jpg';
                        }}
                      />
                    </div>

                    <div className="flex-1 space-y-2.5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="w-7 h-7 rounded-full bg-[#6C10BC] text-white font-display font-bold text-xs flex items-center justify-center">
                            {String(stop.order).padStart(2, '0')}
                          </span>
                          <span
                            className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold ${
                              PHASE_BADGE[stop.phase] || 'bg-zinc-100 text-[#14141A]'
                            }`}
                          >
                            {stop.phase}
                          </span>
                          <span className="text-xs font-medium text-[#71717A] inline-flex items-center gap-1 tabular-nums">
                            <Clock className="w-3 h-3" />
                            {stop.time_slot} ({stop.visit_duration_min}m)
                          </span>
                        </div>

                        <span
                          className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${
                            stop.verification_status === 'VERIFIED'
                              ? 'bg-emerald-50 text-[#10B981] border border-emerald-200'
                              : 'bg-amber-50 text-[#D97706] border border-amber-200'
                          }`}
                        >
                          {stop.verification_status}
                        </span>
                      </div>

                      <div>
                        <h3 className="font-display font-bold text-lg sm:text-xl text-[#14141A]">
                          {stop.name}
                        </h3>
                        <p className="text-xs font-medium text-[#71717A] flex items-center gap-1 mt-0.5">
                          <MapPin className="w-3 h-3 shrink-0 text-[#6C10BC]" />
                          <span>
                            {stop.category} · {stop.address}
                          </span>
                        </p>
                      </div>

                      <p className="text-sm text-[#595053] leading-relaxed">{stop.description}</p>

                      <div className="pt-2.5 flex flex-wrap items-center justify-between gap-3 border-t border-zinc-100">
                        <div className="flex flex-wrap items-center gap-2 text-xs font-semibold tabular-nums">
                          {stop.food_cost_group > 0 && (
                            <span className="px-2.5 py-1 rounded-full bg-[#F6F0FC] text-[#6C10BC]">
                              Food: ₹{Math.round(stop.food_cost_group).toLocaleString('en-IN')} (
                              ₹{Math.round(stop.food_cost_per_person)}/pp)
                            </span>
                          )}
                          {stop.entry_is_free ? (
                            <span className="px-2.5 py-1 rounded-full bg-emerald-50 text-[#10B981] border border-emerald-200">
                              Free (Public Entry)
                            </span>
                          ) : (
                            stop.entry_cost_group > 0 && (
                              <span className="px-2.5 py-1 rounded-full bg-zinc-100 text-[#14141A]">
                                Entry: ₹{Math.round(stop.entry_cost_group).toLocaleString('en-IN')}
                              </span>
                            )
                          )}
                          {stop.activity_cost_group > 0 && (
                            <span className="px-2.5 py-1 rounded-full bg-zinc-100 text-[#14141A]">
                              Activity: ₹
                              {Math.round(stop.activity_cost_group).toLocaleString('en-IN')}
                            </span>
                          )}
                          {stop.shopping_allowance_group > 0 && (
                            <span className="px-2.5 py-1 rounded-full bg-zinc-100 text-[#14141A]">
                              Bazaar Budget: ₹
                              {Math.round(stop.shopping_allowance_group).toLocaleString('en-IN')}
                            </span>
                          )}
                          {stop.cost_range_display && (
                            <span className="text-[11px] font-medium text-[#71717A]">
                              ({stop.cost_range_display})
                            </span>
                          )}
                        </div>

                        <button
                          type="button"
                          disabled={!!busyAction}
                          onClick={(e) => {
                            e.stopPropagation();
                            onSwapStop(stop.order);
                          }}
                          className="no-print px-3.5 py-1.5 rounded-full border border-zinc-200 bg-white hover:border-[#6C10BC] hover:text-[#6C10BC] text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
                        >
                          {isSwapping ? (
                            <Loader2 className="w-3 h-3 animate-spin" />
                          ) : (
                            <ArrowLeftRight className="w-3 h-3" />
                          )}
                          <span>Swap Stop</span>
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}

            {/* Return Journey Card */}
            <div className="print-break-inside-avoid rounded-2xl bg-[#0F071A] text-white p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              <div className="space-y-1">
                <span className="inline-block px-2.5 py-0.5 rounded-full bg-[#6C10BC] text-white text-[10px] font-semibold uppercase tracking-wider">
                  Return Journey
                </span>
                <h4 className="font-display font-bold text-lg">
                  {itinerary.return_journey.from_place} → {itinerary.return_journey.to_locality}
                </h4>
                <p className="text-xs text-white/75 tabular-nums">
                  Mode: <strong className="text-white">{itinerary.return_journey.mode}</strong> ·{' '}
                  {itinerary.return_journey.distance_km} km ·{' '}
                  {itinerary.return_journey.duration_min} min
                </p>
              </div>
              <div className="text-left sm:text-right shrink-0">
                <span className="block text-[11px] font-medium text-white/60">Return Fare</span>
                <span className="font-display font-extrabold text-2xl text-[#EDE2FA] tabular-nums">
                  {itinerary.return_journey.fare_group_inr === 0
                    ? '₹0 (Walk)'
                    : `₹${Math.round(itinerary.return_journey.fare_group_inr).toLocaleString('en-IN')}`}
                </span>
              </div>
            </div>
          </div>

          {/* Sticky Map Column */}
          <div className="no-print lg:col-span-5 lg:sticky lg:top-24">
            <SafarMap
              itinerary={itinerary}
              selectedStopOrder={selectedStopOrder}
              onSelectStop={handleSelectStop}
            />
          </div>
        </div>
      </div>
    </section>
  );
};
