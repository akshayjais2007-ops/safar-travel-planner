import React from 'react';
import { Compass, Map, SlidersHorizontal } from 'lucide-react';
import { useReveal } from '../hooks/useReveal';

const STEPS = [
  {
    num: '01',
    icon: SlidersHorizontal,
    title: 'Set Your Real Constraints',
    description:
      'Pick your exact ₹ budget, starting locality, group size, interests, and feasible Indian transit preferences.',
  },
  {
    num: '02',
    icon: Compass,
    title: 'Geocode & Verify Every Rupee',
    description:
      'FastAPI anchors real spots via OpenStreetMap, runs AI planning, and deterministically verifies every rupee and km.',
  },
  {
    num: '03',
    icon: Map,
    title: 'Swap, Map, Save & Export PDF',
    description:
      'Swap individual stops or downgrade dining in one click, explore the live Leaflet route, save to your account, or print a PDF dossier.',
  },
];

export const HowItWorks: React.FC = () => {
  const { ref, visible } = useReveal<HTMLElement>();

  return (
    <section
      id="how-it-works"
      ref={ref}
      className={`no-print reveal-section ${
        visible ? 'is-visible' : ''
      } bg-[#0F071A] text-white py-16 lg:py-20 border-b border-white/10`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-14">
          <span className="inline-block px-3.5 py-1 rounded-full bg-white/10 border border-white/15 text-xs font-semibold uppercase tracking-wider text-[#EDE2FA] mb-3">
            Three-Step Architecture
          </span>
          <h2 className="font-display font-extrabold text-3xl sm:text-4xl tracking-[-0.03em]">
            How SAFAR builds your perfect day
          </h2>
          <p className="mt-3 text-sm sm:text-base text-white/70">
            Zero guesswork—every meal, ticket, and auto fare is checked before you step out.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 lg:gap-8">
          {STEPS.map((step) => {
            const Icon = step.icon;
            return (
              <div
                key={step.num}
                className="rounded-2xl bg-white/[0.04] border border-white/10 hover:border-[#6C10BC] p-7 transition-all duration-300 hover:-translate-y-1"
              >
                <div className="flex items-center justify-between mb-6">
                  <div className="w-12 h-12 rounded-xl bg-[#6C10BC] flex items-center justify-center text-white">
                    <Icon className="w-5 h-5" />
                  </div>
                  <span className="font-display font-extrabold text-2xl text-white/25">
                    {step.num}
                  </span>
                </div>
                <h3 className="font-display font-bold text-xl text-white mb-2.5">
                  {step.title}
                </h3>
                <p className="text-sm text-white/75 leading-relaxed">{step.description}</p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
};
