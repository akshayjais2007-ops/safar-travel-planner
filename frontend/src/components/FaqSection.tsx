import React, { useState } from 'react';
import { ChevronDown, HelpCircle } from 'lucide-react';
import { useReveal } from '../hooks/useReveal';

const FAQS = [
  {
    q: 'How does SAFAR guarantee zero hidden ₹0 meal or transit traps?',
    a: 'Every itinerary returned by the AI or curated city engine goes through a deterministic FastAPI validation layer. Meals (Breakfast, Lunch, Dinner, Snacks), paid monument tickets, and transport legs are never allowed to remain ₹0—only genuinely free public parks, beaches, and open bazaars display "Free (Public Entry)".',
  },
  {
    q: 'Why does SAFAR block Metro routes in cities like Udaipur or Pondicherry?',
    a: 'SAFAR maintains a verified list of operational Indian urban Metro networks (Delhi NCR, Jaipur, Mumbai, Bengaluru, Hyderabad, Chennai, Kolkata, Pune, Kochi, Ahmedabad, etc.). If you select Metro in a city without one, SAFAR automatically falls back to Auto-rickshaw, Bus, or Bike and explains why.',
  },
  {
    q: 'How does the 2.0 km walking feasibility cap work?',
    a: 'For any point-to-point leg exceeding 2.0 km, SAFAR overrides Walking with a feasible motorized transit option from your preferences so you never get told to walk 6 km in peak Indian afternoon heat.',
  },
  {
    q: 'What happens if my itinerary goes over my ₹ budget?',
    a: 'SAFAR never silently hides overages. It displays a clear Rose Red budget alert showing the exact overage amount and surfaces one-click Cheaper Alternatives (downgrading dining to verified local eateries, shifting cabs to Metro/Bus, or swapping paid stops for free heritage walks).',
  },
  {
    q: 'Can I save trips, share links, and export a PDF dossier?',
    a: 'Yes. Logged-in users can pin favorite trips privately to SQLite, copy live shareable /trip/{id} permalinks, and export a clean print-formatted PDF dossier with addresses, timings, and itemized ₹ breakdown.',
  },
];

export const FaqSection: React.FC = () => {
  const [openIdx, setOpenIdx] = useState<number | null>(0);
  const { ref, visible } = useReveal<HTMLElement>();

  return (
    <section
      id="faq"
      ref={ref}
      className={`no-print reveal-section ${
        visible ? 'is-visible' : ''
      } bg-[#FAFAFC] py-16 lg:py-20 border-b border-zinc-200`}
    >
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-10">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#F6F0FC] text-[#6C10BC] text-xs font-semibold uppercase tracking-wider mb-3">
            <HelpCircle className="w-3.5 h-3.5" />
            Frequently Asked Questions
          </span>
          <h2 className="font-display font-extrabold text-3xl sm:text-4xl text-[#14141A]">
            Everything you need to know
          </h2>
        </div>

        <div className="space-y-3">
          {FAQS.map((item, idx) => {
            const isOpen = openIdx === idx;
            return (
              <div
                key={item.q}
                className={`rounded-2xl bg-white border transition-colors ${
                  isOpen ? 'border-[#6C10BC] shadow-vedam' : 'border-zinc-200'
                }`}
              >
                <button
                  type="button"
                  onClick={() => setOpenIdx(isOpen ? null : idx)}
                  className="w-full px-6 py-4 text-left flex items-center justify-between gap-4"
                >
                  <span className="font-display font-bold text-base sm:text-lg text-[#14141A]">
                    {item.q}
                  </span>
                  <ChevronDown
                    className={`w-5 h-5 text-[#6C10BC] shrink-0 transition-transform duration-300 ${
                      isOpen ? 'rotate-180' : ''
                    }`}
                  />
                </button>
                <div
                  className={`grid transition-all duration-300 ease-out ${
                    isOpen ? 'grid-rows-[1fr] opacity-100' : 'grid-rows-[0fr] opacity-0'
                  }`}
                >
                  <div className="overflow-hidden">
                    <p className="px-6 pb-5 text-sm sm:text-base text-[#595053] leading-relaxed">
                      {item.a}
                    </p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
};
