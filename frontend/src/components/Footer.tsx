import React from 'react';
import { ArrowRight, Compass, Globe, Mail } from 'lucide-react';
import type { UserProfile } from '../types/safar';

interface FooterProps {
  user: UserProfile | null;
  onOpenAuth: (mode: 'login' | 'signup') => void;
}

export const Footer: React.FC<FooterProps> = ({ user, onOpenAuth }) => {
  return (
    <footer className="no-print bg-[#0F071A] text-white">
      {/* CTA Band */}
      <div className="border-b border-white/10">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-14 text-center space-y-5">
          <span className="inline-block px-3.5 py-1 rounded-full bg-[#6C10BC]/30 border border-[#6C10BC]/60 text-xs font-semibold uppercase tracking-wider text-[#EDE2FA]">
            Your Budget. Your Interests. Your Perfect Day.
          </span>
          <h2 className="font-display font-extrabold text-3xl sm:text-5xl tracking-[-0.03em]">
            Ready to plan your ₹1,000 perfect day?
          </h2>
          <p className="text-sm sm:text-base text-white/70 max-w-xl mx-auto">
            Verify every meal, ticket, and Indian transit fare before you leave home.
          </p>
          <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
            <a
              href="#planner"
              className="inline-flex items-center gap-2 px-7 py-3.5 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white font-semibold text-sm shadow-vedamLg transition-all hover:-translate-y-0.5"
            >
              <span>Plan Your Day Free</span>
              <ArrowRight className="w-4 h-4" />
            </a>
            {!user && (
              <button
                type="button"
                onClick={() => onOpenAuth('signup')}
                className="px-6 py-3.5 rounded-full bg-white/10 hover:bg-white/15 border border-white/15 text-white font-semibold text-sm transition-colors"
              >
                Create Free Account
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Footer Links */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8 pb-10 border-b border-white/10">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-[#6C10BC] flex items-center justify-center">
                <Compass className="w-5 h-5 text-white" />
              </div>
              <span className="font-display font-extrabold text-xl tracking-[-0.03em]">
                SAFAR
              </span>
            </div>
            <p className="text-sm text-white/60 leading-relaxed">
              Smart Indian day-trip planning powered by deterministic ₹ math, OpenStreetMap
              grounding, and real local transit awareness.
            </p>
          </div>

          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[#EDE2FA] mb-3.5">
              Platform
            </h4>
            <ul className="space-y-2 text-sm text-white/65">
              <li>
                <a href="#explore-cities" className="hover:text-white transition-colors">
                  Explore Cities
                </a>
              </li>
              <li>
                <a href="#planner" className="hover:text-white transition-colors">
                  Trip Planner
                </a>
              </li>
              <li>
                <a href="#compare" className="hover:text-white transition-colors">
                  SAFAR vs Others
                </a>
              </li>
              <li>
                <a href="#faq" className="hover:text-white transition-colors">
                  FAQ
                </a>
              </li>
            </ul>
          </div>

          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[#EDE2FA] mb-3.5">
              Curated Hubs
            </h4>
            <ul className="space-y-2 text-sm text-white/65">
              <li>Delhi NCR &amp; Jaipur</li>
              <li>South Mumbai &amp; Pune</li>
              <li>Bengaluru &amp; Hyderabad</li>
              <li>Udaipur, Pondicherry &amp; Kolkata</li>
            </ul>
          </div>

          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[#EDE2FA] mb-3.5">
              Connect
            </h4>
            <div className="flex items-center gap-2.5">
              <a
                href="#top"
                aria-label="SAFAR Home"
                className="w-9 h-9 rounded-full border border-white/15 flex items-center justify-center text-white/80 hover:bg-[#6C10BC] hover:border-[#6C10BC] hover:text-white transition-colors"
              >
                <Globe className="w-4 h-4" />
              </a>
              <a
                href="#planner"
                aria-label="Plan a Trip"
                className="w-9 h-9 rounded-full border border-white/15 flex items-center justify-center text-white/80 hover:bg-[#6C10BC] hover:border-[#6C10BC] hover:text-white transition-colors"
              >
                <Mail className="w-4 h-4" />
              </a>
            </div>
            <p className="mt-4 text-xs text-white/45">
              © {new Date().getFullYear()} SAFAR · INR Ledger Verified
            </p>
          </div>
        </div>

        <div className="pt-6 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-white/45">
          <span>Built with FastAPI, SQLite, OpenStreetMap &amp; React</span>
          <span>Production Single-Server Ready</span>
        </div>
      </div>
    </footer>
  );
};
