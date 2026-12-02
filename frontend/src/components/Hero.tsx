import React, { useEffect, useState } from 'react';
import { ArrowRight, CheckCircle2, Compass, MapPin, ShieldCheck, Sparkles } from 'lucide-react';
import { HERO_SHOWCASE_CIRCUITS, type HeroShowcaseCard } from '../data/circuits';

interface HeroProps {
  onSelectCircuit: (circuit: HeroShowcaseCard) => void;
}

const REEL_IMAGES = [
  '/images/jaipur-hawa.jpg',
  '/images/mumbai-marine.jpg',
  '/images/udaipur-ghats.jpg',
  '/images/kolkata-park.jpg',
];

export const Hero: React.FC<HeroProps> = ({ onSelectCircuit }) => {
  const [reelIdx, setReelIdx] = useState(0);

  useEffect(() => {
    const id = window.setInterval(() => {
      setReelIdx((i) => (i + 1) % REEL_IMAGES.length);
    }, 6000);
    return () => window.clearInterval(id);
  }, []);

  return (
    <section
      id="top"
      className="no-print relative min-h-[640px] lg:min-h-[700px] flex flex-col justify-between overflow-hidden bg-[#0F071A]"
    >
      {/* Full-Bleed Ambient Indian Travel Motion Backdrop */}
      <div className="absolute inset-0 pointer-events-none select-none overflow-hidden">
        {REEL_IMAGES.map((src, idx) => (
          <img
            key={src}
            src={src}
            alt=""
            aria-hidden="true"
            className={`absolute inset-0 w-full h-full object-cover animate-hero-reel transition-opacity duration-1000 ${
              idx === reelIdx ? 'opacity-70' : 'opacity-0'
            }`}
          />
        ))}
        {/* Smooth Dark-Violet Readability Overlay */}
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(180deg, rgba(15,7,26,0.72) 0%, rgba(15,7,26,0.88) 100%)',
          }}
        />
        {/* Subtle Purple Radial Glow */}
        <div
          className="absolute -top-32 left-1/3 w-[520px] h-[520px] rounded-full opacity-25 blur-3xl"
          style={{ background: 'radial-gradient(circle, #6C10BC 0%, transparent 70%)' }}
        />
      </div>

      {/* Main Hero Copy */}
      <div className="relative z-10 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 pt-14 sm:pt-20 pb-10">
        <div className="max-w-3xl space-y-6">
          {/* Translucent Pill Badge */}
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/10 backdrop-blur-md border border-white/15 text-xs font-semibold uppercase tracking-[0.14em] text-[#EDE2FA]">
            <Sparkles className="w-3.5 h-3.5 text-[#EDE2FA]" />
            <span>AI-POWERED INDIAN DAY-TRIP PLANNER</span>
          </div>

          {/* Bold White Display Heading */}
          <h1 className="font-display font-extrabold text-4xl sm:text-6xl lg:text-[64px] text-white leading-[1.06] tracking-[-0.03em]">
            Where do you want to{' '}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#EDE2FA] via-[#D8B4FE] to-[#A855F7]">
              go
            </span>{' '}
            today?
          </h1>

          {/* Subtitle */}
          <p className="text-base sm:text-xl text-white/80 leading-relaxed max-w-2xl">
            Tell us your budget. We&apos;ll plan your perfect day — breakfast to dinner, real
            transport fares, zero hidden <span className="text-white font-semibold">₹0</span> traps.
          </p>

          {/* Action Row */}
          <div className="flex flex-wrap items-center gap-4 pt-2">
            <a
              href="#planner"
              className="inline-flex items-center gap-2.5 px-7 py-3.5 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white font-semibold text-sm sm:text-base shadow-vedamLg transition-all hover:-translate-y-0.5"
            >
              <span>Start Planning</span>
              <ArrowRight className="w-4 h-4" />
            </a>
            <a
              href="#explore-cities"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-full bg-white/10 hover:bg-white/20 backdrop-blur-md border border-white/20 text-white font-semibold text-sm sm:text-base transition-all"
            >
              <Compass className="w-4 h-4 text-[#EDE2FA]" />
              <span>Explore Popular Circuits</span>
            </a>
          </div>

          {/* Compact Trust Indicators */}
          <div className="flex flex-wrap items-center gap-x-6 gap-y-2 pt-2 text-xs sm:text-sm text-white/75 font-medium">
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-[#10B981]" />
              Server-Verified ₹ Math
            </span>
            <span className="inline-flex items-center gap-1.5">
              <ShieldCheck className="w-4 h-4 text-[#EDE2FA]" />
              2.0 km Pedestrian Cap
            </span>
            <span className="inline-flex items-center gap-1.5">
              <MapPin className="w-4 h-4 text-[#EDE2FA]" />
              OpenStreetMap Grounded
            </span>
          </div>
        </div>
      </div>

      {/* Bottom-Anchored Destination Showcase Cards (Vedam Campus Explorer Pattern) */}
      <div className="relative z-10 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 pb-8 sm:pb-10">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {HERO_SHOWCASE_CIRCUITS.map((card) => (
            <button
              key={card.id}
              type="button"
              onClick={() => onSelectCircuit(card)}
              className="group text-left rounded-2xl bg-white/95 backdrop-blur-md border border-white/40 hover:border-[#6C10BC] p-4 shadow-vedam transition-all duration-300 hover:-translate-y-1 flex flex-col justify-between gap-3"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <span className="inline-block text-[11px] font-semibold uppercase tracking-wider text-[#6C10BC] bg-[#F6F0FC] px-2.5 py-0.5 rounded-full">
                    {card.region}
                  </span>
                  <h2 className="font-display font-bold text-base text-[#14141A] mt-2 leading-snug group-hover:text-[#6C10BC] transition-colors">
                    {card.title}
                  </h2>
                </div>
                <div className="w-12 h-12 rounded-xl overflow-hidden shrink-0 border border-zinc-200">
                  <img
                    src={card.img}
                    alt={card.city}
                    className="vedam-photo w-full h-full object-cover"
                  />
                </div>
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-zinc-100 text-xs">
                <span className="font-semibold text-[#595053] tabular-nums">
                  From ₹{card.budget.toLocaleString('en-IN')}
                </span>
                <span className="font-semibold text-[#6C10BC] inline-flex items-center gap-1 group-hover:translate-x-0.5 transition-transform">
                  Explore Circuit <ArrowRight className="w-3.5 h-3.5" />
                </span>
              </div>
            </button>
          ))}
        </div>
      </div>
    </section>
  );
};
