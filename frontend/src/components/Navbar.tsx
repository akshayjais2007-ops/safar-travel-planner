import React, { useEffect, useRef, useState } from 'react';
import {
  Bookmark,
  ChevronDown,
  Compass,
  LogOut,
  MapPin,
  Menu,
  X,
} from 'lucide-react';
import type { UserProfile } from '../types/safar';

interface NavbarProps {
  user: UserProfile | null;
  onOpenAuth: (mode: 'login' | 'signup') => void;
  onOpenSavedDrawer: () => void;
  onLogout: () => Promise<void>;
  onUpdateHomeCity: (city: string) => Promise<void>;
}

export const Navbar: React.FC<NavbarProps> = ({
  user,
  onOpenAuth,
  onOpenSavedDrawer,
  onLogout,
  onUpdateHomeCity,
}) => {
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [editingCity, setEditingCity] = useState(false);
  const [cityInput, setCityInput] = useState(user?.home_city || '');
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setCityInput(user?.home_city || '');
  }, [user?.home_city]);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setDropdownOpen(false);
        setEditingCity(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const initials = user
    ? user.full_name
        .split(' ')
        .map((n) => n[0])
        .slice(0, 2)
        .join('')
        .toUpperCase()
    : '';
  const firstName = user ? user.full_name.split(' ')[0] : '';

  const handleSaveCity = async (e: React.FormEvent) => {
    e.preventDefault();
    await onUpdateHomeCity(cityInput.trim());
    setEditingCity(false);
  };

  return (
    <>
      {/* Top Announcement Ribbon */}
      <a
        href="#planner"
        className="no-print block w-full bg-gradient-to-r from-[#6C10BC] to-[#4A0A82] text-white py-2 px-4 text-center text-xs sm:text-[13px] font-medium hover:brightness-110 transition-all"
      >
        <span>
          ✨ SAFAR AI 2.0 is live — Real ₹ budget math, honest local transit &amp; instant PDF
          itineraries · <strong className="underline underline-offset-2">Plan your day free →</strong>
        </span>
      </a>

      {/* Sticky Glassmorphic Navigation Bar */}
      <header className="no-print sticky top-0 z-50 h-16 sm:h-20 bg-white/90 backdrop-blur-md border-b border-zinc-200">
        <div className="max-w-7xl mx-auto h-full px-4 sm:px-6 lg:px-8 flex items-center justify-between gap-4">
          {/* Left: Clean SAFAR Logo Mark */}
          <a href="#top" className="flex items-center gap-2.5 group shrink-0">
            <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-xl bg-[#6C10BC] flex items-center justify-center shadow-sm transition-transform duration-200 group-hover:scale-105">
              <Compass className="w-5 h-5 text-white stroke-[2.2]" />
            </div>
            <div className="flex flex-col leading-none">
              <span className="font-display font-extrabold text-xl tracking-[-0.03em] text-[#14141A]">
                SAFAR
              </span>
              <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[#71717A]">
                Smart Travel AI
              </span>
            </div>
          </a>

          {/* Center: Clean Horizontal Nav Links */}
          <nav className="hidden lg:flex items-center gap-7 text-sm font-medium text-[#595053]">
            <a href="#explore-cities" className="hover:text-[#6C10BC] transition-colors">
              Explore Cities
            </a>
            <a href="#planner" className="hover:text-[#6C10BC] transition-colors">
              Plan a Trip
            </a>
            <a href="#compare" className="hover:text-[#6C10BC] transition-colors">
              SAFAR vs Others
            </a>
            <a href="#how-it-works" className="hover:text-[#6C10BC] transition-colors">
              How It Works
            </a>
            <button
              type="button"
              onClick={onOpenSavedDrawer}
              className="hover:text-[#6C10BC] transition-colors inline-flex items-center gap-1.5"
            >
              <span>Saved Trips</span>
              {user && user.saved_count > 0 && (
                <span className="px-1.5 py-0.5 text-[11px] font-semibold rounded-full bg-[#EDE2FA] text-[#6C10BC]">
                  {user.saved_count}
                </span>
              )}
            </button>
            <a href="#faq" className="hover:text-[#6C10BC] transition-colors">
              FAQ
            </a>
          </nav>

          {/* Right: Auth-Aware Controls */}
          <div className="hidden lg:flex items-center gap-3">
            {!user ? (
              <>
                <button
                  type="button"
                  onClick={() => onOpenAuth('login')}
                  className="px-4 py-2 text-sm font-semibold text-[#14141A] hover:text-[#6C10BC] rounded-full transition-colors"
                >
                  Log In
                </button>
                <a
                  href="#planner"
                  className="px-5 py-2.5 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white text-sm font-semibold shadow-sm transition-all hover:-translate-y-0.5"
                >
                  Start Planning
                </a>
              </>
            ) : (
              <div className="relative" ref={dropdownRef}>
                <button
                  type="button"
                  onClick={() => setDropdownOpen((v) => !v)}
                  className="flex items-center gap-2.5 pl-1.5 pr-3.5 py-1.5 rounded-full bg-[#F6F0FC] border border-[#EDE2FA] hover:border-[#6C10BC] text-sm font-semibold text-[#14141A] transition-colors"
                >
                  <span className="w-7 h-7 rounded-full bg-[#6C10BC] text-white flex items-center justify-center text-xs font-bold">
                    {initials}
                  </span>
                  <span>{firstName}</span>
                  <ChevronDown className="w-4 h-4 text-[#595053]" />
                </button>

                {dropdownOpen && (
                  <div className="absolute right-0 mt-2.5 w-72 bg-white rounded-2xl border border-zinc-200 shadow-vedamLg p-3 z-50">
                    <div className="pb-2.5 mb-2.5 border-b border-zinc-100">
                      <p className="font-display font-bold text-sm text-[#14141A]">
                        {user.full_name}
                      </p>
                      <p className="text-xs text-[#71717A] truncate">{user.email}</p>
                      {user.home_city && (
                        <p className="mt-1.5 inline-flex items-center gap-1 text-[11px] font-semibold bg-[#F6F0FC] text-[#6C10BC] px-2.5 py-0.5 rounded-full">
                          <MapPin className="w-3 h-3" />
                          Home: {user.home_city}
                        </p>
                      )}
                    </div>

                    <div className="space-y-1">
                      <button
                        type="button"
                        onClick={() => {
                          setDropdownOpen(false);
                          onOpenSavedDrawer();
                        }}
                        className="w-full flex items-center justify-between px-3 py-2 rounded-xl text-left text-sm font-medium text-[#14141A] hover:bg-[#F6F0FC] hover:text-[#6C10BC] transition-colors"
                      >
                        <span className="flex items-center gap-2">
                          <Bookmark className="w-4 h-4" />
                          My Saved Trips
                        </span>
                        <span className="text-xs px-2 py-0.5 rounded-full bg-[#EDE2FA] text-[#6C10BC] font-semibold">
                          {user.saved_count}
                        </span>
                      </button>

                      <button
                        type="button"
                        onClick={() => setEditingCity((v) => !v)}
                        className="w-full flex items-center gap-2 px-3 py-2 rounded-xl text-left text-sm font-medium text-[#14141A] hover:bg-[#F6F0FC] hover:text-[#6C10BC] transition-colors"
                      >
                        <MapPin className="w-4 h-4" />
                        Home City &amp; Profile
                      </button>

                      {editingCity && (
                        <form
                          onSubmit={handleSaveCity}
                          className="p-2.5 bg-[#FAFAFC] rounded-xl border border-zinc-200 space-y-2"
                        >
                          <input
                            type="text"
                            value={cityInput}
                            onChange={(e) => setCityInput(e.target.value)}
                            placeholder="e.g. Jaipur, Bengaluru"
                            className="w-full px-3 py-1.5 text-sm bg-white border border-zinc-200 rounded-lg focus:outline-none focus:border-[#6C10BC]"
                          />
                          <button
                            type="submit"
                            className="w-full py-1.5 text-xs font-semibold bg-[#6C10BC] hover:bg-[#560C96] text-white rounded-full transition-colors"
                          >
                            Save Home City
                          </button>
                        </form>
                      )}

                      <button
                        type="button"
                        onClick={async () => {
                          setDropdownOpen(false);
                          await onLogout();
                        }}
                        className="w-full flex items-center gap-2 px-3 py-2 rounded-xl text-left text-sm font-medium text-[#EF4444] hover:bg-red-50 transition-colors"
                      >
                        <LogOut className="w-4 h-4" />
                        Log Out
                      </button>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Mobile Menu Trigger */}
          <button
            type="button"
            onClick={() => setMobileMenuOpen((v) => !v)}
            className="lg:hidden p-2 rounded-xl border border-zinc-200 bg-white text-[#14141A]"
            aria-label="Toggle Menu"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {/* Mobile Drawer */}
        {mobileMenuOpen && (
          <div className="lg:hidden bg-white border-b border-zinc-200 px-4 py-4 space-y-3 shadow-lg">
            <div className="flex flex-col gap-2 text-sm font-medium text-[#595053]">
              <a
                href="#explore-cities"
                onClick={() => setMobileMenuOpen(false)}
                className="py-1.5 hover:text-[#6C10BC]"
              >
                Explore Cities
              </a>
              <a
                href="#planner"
                onClick={() => setMobileMenuOpen(false)}
                className="py-1.5 hover:text-[#6C10BC]"
              >
                Plan a Trip
              </a>
              <a
                href="#compare"
                onClick={() => setMobileMenuOpen(false)}
                className="py-1.5 hover:text-[#6C10BC]"
              >
                SAFAR vs Others
              </a>
              <a
                href="#how-it-works"
                onClick={() => setMobileMenuOpen(false)}
                className="py-1.5 hover:text-[#6C10BC]"
              >
                How It Works
              </a>
              <button
                type="button"
                onClick={() => {
                  setMobileMenuOpen(false);
                  onOpenSavedDrawer();
                }}
                className="py-1.5 text-left hover:text-[#6C10BC]"
              >
                Saved Trips {user ? `(${user.saved_count})` : ''}
              </button>
              <a
                href="#faq"
                onClick={() => setMobileMenuOpen(false)}
                className="py-1.5 hover:text-[#6C10BC]"
              >
                FAQ
              </a>
            </div>
            <div className="pt-3 border-t border-zinc-100 flex items-center gap-3">
              {!user ? (
                <>
                  <button
                    type="button"
                    onClick={() => {
                      setMobileMenuOpen(false);
                      onOpenAuth('login');
                    }}
                    className="flex-1 py-2.5 rounded-full border border-zinc-200 text-xs font-semibold text-[#14141A]"
                  >
                    Log In
                  </button>
                  <a
                    href="#planner"
                    onClick={() => setMobileMenuOpen(false)}
                    className="flex-1 py-2.5 text-center rounded-full bg-[#6C10BC] text-white text-xs font-semibold"
                  >
                    Start Planning
                  </a>
                </>
              ) : (
                <button
                  type="button"
                  onClick={async () => {
                    setMobileMenuOpen(false);
                    await onLogout();
                  }}
                  className="w-full py-2.5 rounded-full bg-[#EF4444] text-white text-xs font-semibold"
                >
                  Log Out ({firstName})
                </button>
              )}
            </div>
          </div>
        )}
      </header>
    </>
  );
};
