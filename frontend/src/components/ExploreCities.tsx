import React, { useMemo, useState } from 'react';
import { ArrowUpRight, Clock, Compass, MapPin } from 'lucide-react';
import { CURATED_CIRCUITS, type HeroShowcaseCard } from '../data/circuits';
import { useReveal } from '../hooks/useReveal';

interface ExploreCitiesProps {
  onSelectCircuit: (circuit: HeroShowcaseCard) => void;
}

export const ExploreCities: React.FC<ExploreCitiesProps> = ({ onSelectCircuit }) => {
  const [filter, setFilter] = useState<'all' | 'under_1000' | '1000_2000'>('all');
  const { ref, visible } = useReveal<HTMLElement>();

  const filtered = useMemo(() => {
    if (filter === 'all') return CURATED_CIRCUITS;
    return CURATED_CIRCUITS.filter((c) => c.budgetTier === filter);
  }, [filter]);

  return (
    <section
      id="explore-cities"
      ref={ref}
      className={`no-print reveal-section ${
        visible ? 'is-visible' : ''
      } bg-[#FAFAFC] py-16 lg:py-20 border-b border-zinc-200`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col md:flex-row md:items-end md:justify-between gap-6 mb-10">
          <div>
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F6F0FC] text-[#6C10BC] text-xs font-semibold uppercase tracking-wider mb-3">
              <Compass className="w-3.5 h-3.5" />
              Explore Indian Cities
            </span>
            <h2 className="font-display font-extrabold text-3xl sm:text-4xl text-[#14141A]">
              Ready-to-run circuits across 9 Indian hubs
            </h2>
            <p className="mt-2 text-sm sm:text-base text-[#595053] max-w-2xl">
              Click any circuit to pre-fill the planner with realistic localities, fares, and
              interests.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {(
              [
                { id: 'all', label: 'All Circuits' },
                { id: 'under_1000', label: 'Under ₹1,000' },
                { id: '1000_2000', label: '₹1,000 – ₹2,000' },
              ] as const
            ).map((pill) => (
              <button
                key={pill.id}
                type="button"
                onClick={() => setFilter(pill.id)}
                className={`px-4 py-2 rounded-full text-xs font-semibold transition-all ${
                  filter === pill.id
                    ? 'bg-[#6C10BC] text-white shadow-sm'
                    : 'bg-white border border-zinc-200 text-[#595053] hover:border-[#6C10BC] hover:text-[#6C10BC]'
                }`}
              >
                {pill.label}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((circuit) => (
            <button
              key={circuit.id}
              type="button"
              onClick={() => onSelectCircuit(circuit)}
              className="group vedam-card vedam-card-hover text-left overflow-hidden flex flex-col"
            >
              <div className="relative h-48 w-full overflow-hidden bg-zinc-100">
                <img
                  src={circuit.img}
                  alt={`${circuit.title} in ${circuit.city}`}
                  className="vedam-photo w-full h-full object-cover"
                  loading="lazy"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-[#0F071A]/70 via-transparent to-transparent" />
                <div className="absolute top-3 left-3 right-3 flex items-center justify-between">
                  <span className="px-3 py-1 rounded-full bg-white/95 text-[#14141A] text-xs font-semibold">
                    {circuit.city}
                  </span>
                  <span className="px-3 py-1 rounded-full bg-[#6C10BC] text-white text-xs font-bold tabular-nums">
                    ₹{circuit.budget.toLocaleString('en-IN')}
                  </span>
                </div>
                <span className="absolute bottom-3 left-3 inline-flex items-center gap-1 text-xs font-medium text-white/95">
                  <MapPin className="w-3.5 h-3.5 text-[#EDE2FA]" />
                  {circuit.locality}
                </span>
              </div>

              <div className="p-5 flex-1 flex flex-col justify-between gap-3">
                <div>
                  <h3 className="font-display font-bold text-lg text-[#14141A] group-hover:text-[#6C10BC] transition-colors">
                    {circuit.title}
                  </h3>
                  <p className="mt-1.5 text-sm text-[#595053] leading-relaxed">
                    {circuit.highlight}
                  </p>
                </div>

                <div className="pt-3 border-t border-zinc-100 flex items-center justify-between text-xs">
                  <span className="inline-flex items-center gap-1 text-[#71717A] font-medium">
                    <Clock className="w-3.5 h-3.5" />
                    {circuit.durationLabel}
                  </span>
                  <span className="inline-flex items-center gap-1 font-semibold text-[#6C10BC]">
                    Load Circuit <ArrowUpRight className="w-3.5 h-3.5" />
                  </span>
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>
    </section>
  );
};
