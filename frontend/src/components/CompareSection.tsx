import React from 'react';
import { Check, ShieldCheck, X } from 'lucide-react';
import { useReveal } from '../hooks/useReveal';

const GENERIC_PROBLEMS = [
  'Hallucinates ₹0 for breakfast, dinner, or paid monument tickets',
  'Suggests 7 km "walks" across flyovers in peak afternoon heat',
  'Invents Metro stations in Udaipur, Pondicherry, and Goa',
  'Silently blows past your ₹1,000 cap with zero rescue options',
];

const SAFAR_SOLUTIONS = [
  'Server-verified ₹ ledger math with zero silent ₹0 food or transit traps',
  'Honest VERIFIED vs. ESTIMATED cost tags & realistic rupee ranges',
  'Real OpenStreetMap coordinates + strict 2.0 km pedestrian cap',
  'One-click Budget Rescue swaps & affordable eatery downgrades',
];

export const CompareSection: React.FC = () => {
  const { ref, visible } = useReveal<HTMLElement>();

  return (
    <section
      id="compare"
      ref={ref}
      className={`no-print reveal-section ${
        visible ? 'is-visible' : ''
      } bg-white py-16 lg:py-20 border-b border-zinc-200`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="max-w-2xl mb-12">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F6F0FC] text-[#6C10BC] text-xs font-semibold uppercase tracking-wider mb-3">
            <ShieldCheck className="w-3.5 h-3.5" />
            SAFAR vs Others
          </span>
          <h2 className="font-display font-extrabold text-3xl sm:text-4xl text-[#14141A]">
            Built for Indian street reality, not generic AI prompts.
          </h2>
          <p className="mt-3 text-base text-[#595053]">
            Every itinerary runs through deterministic backend validation before a single stop hits
            your screen.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Card A: Generic Travel AI */}
          <div className="rounded-2xl bg-[#FAFAFC] border border-zinc-200 p-7 sm:p-8">
            <div className="flex items-center justify-between mb-5">
              <span className="px-3 py-1 rounded-full bg-zinc-200/70 text-[#595053] text-xs font-semibold">
                Generic Travel AI
              </span>
              <span className="text-xs font-medium text-[#71717A]">Unverified Output</span>
            </div>
            <h3 className="font-display font-bold text-2xl text-[#14141A] mb-5">
              Raw Prompt Guesswork
            </h3>
            <ul className="space-y-4">
              {GENERIC_PROBLEMS.map((item) => (
                <li key={item} className="flex items-start gap-3 text-sm sm:text-base text-[#595053]">
                  <span className="mt-0.5 w-6 h-6 rounded-full bg-red-50 border border-red-200 flex items-center justify-center shrink-0 text-[#EF4444]">
                    <X className="w-3.5 h-3.5 stroke-[2.5]" />
                  </span>
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Card B: The SAFAR Engine */}
          <div className="vedam-card border-[#EDE2FA] bg-gradient-to-br from-white via-white to-[#F6F0FC] p-7 sm:p-8">
            <div className="flex items-center justify-between mb-5">
              <span className="px-3 py-1 rounded-full bg-[#6C10BC] text-white text-xs font-semibold">
                The SAFAR Engine
              </span>
              <span className="text-xs font-semibold text-[#10B981]">
                FastAPI + OSM Grounded
              </span>
            </div>
            <h3 className="font-display font-bold text-2xl text-[#14141A] mb-5">
              Deterministic ₹ Ledger
            </h3>
            <ul className="space-y-4">
              {SAFAR_SOLUTIONS.map((item) => (
                <li
                  key={item}
                  className="flex items-start gap-3 text-sm sm:text-base font-medium text-[#14141A]"
                >
                  <span className="mt-0.5 w-6 h-6 rounded-full bg-[#10B981]/15 border border-[#10B981]/30 flex items-center justify-center shrink-0 text-[#10B981]">
                    <Check className="w-3.5 h-3.5 stroke-[2.5]" />
                  </span>
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
};
