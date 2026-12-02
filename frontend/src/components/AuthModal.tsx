import React, { useState } from 'react';
import { CheckCircle2, Compass, Eye, EyeOff, Loader2, X } from 'lucide-react';
import { api } from '../api/client';
import type { UserProfile } from '../types/safar';

interface AuthModalProps {
  open: boolean;
  initialMode: 'login' | 'signup';
  pendingActionNote?: string | null;
  onClose: () => void;
  onSuccess: (user: UserProfile) => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({
  open,
  initialMode,
  pendingActionNote,
  onClose,
  onSuccess,
}) => {
  const [mode, setMode] = useState<'login' | 'signup'>(initialMode);
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [homeCity, setHomeCity] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  React.useEffect(() => {
    setMode(initialMode);
    setError(null);
  }, [initialMode, open]);

  if (!open) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (mode === 'signup') {
      if (fullName.trim().length < 2) {
        setError('Please enter your full name.');
        return;
      }
      if (password.length < 8) {
        setError('Password must be at least 8 characters long.');
        return;
      }
    }

    setSubmitting(true);
    try {
      const user =
        mode === 'signup'
          ? await api.signup({
              full_name: fullName.trim(),
              email: email.trim(),
              password,
              home_city: homeCity.trim() || undefined,
            })
          : await api.login({ email: email.trim(), password });

      onSuccess(user);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div
      className="no-print fixed inset-0 z-50 bg-[#0F071A]/70 backdrop-blur-sm flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
    >
      <div className="relative w-full max-w-4xl rounded-3xl overflow-hidden bg-white border border-zinc-200 shadow-vedamLg grid grid-cols-1 md:grid-cols-12">
        <button
          type="button"
          onClick={onClose}
          aria-label="Close authentication modal"
          className="absolute top-4 right-4 z-10 w-9 h-9 rounded-full bg-zinc-100 hover:bg-[#F6F0FC] text-[#14141A] flex items-center justify-center transition-colors"
        >
          <X className="w-4 h-4" />
        </button>

        {/* Left Panel (Desktop): Deep Violet Brand Canvas */}
        <div className="hidden md:flex md:col-span-5 bg-gradient-to-br from-[#0F071A] via-[#3B0764] to-[#6C10BC] text-white p-8 flex-col justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-white/15 flex items-center justify-center">
              <Compass className="w-5 h-5 text-white" />
            </div>
            <span className="font-display font-extrabold text-xl tracking-[-0.03em]">SAFAR</span>
          </div>

          <div className="space-y-4">
            <span className="inline-block px-3 py-1 rounded-full bg-white/10 border border-white/15 text-[11px] font-semibold uppercase tracking-wider text-[#EDE2FA]">
              Traveller Account
            </span>
            <h3 className="font-display font-extrabold text-3xl leading-tight">
              Save trips, sync your home city, plan faster.
            </h3>
            <ul className="space-y-2.5 text-xs font-medium text-white/85">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0" />
                Private SQLite-backed saved itineraries
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0" />
                Auto-prefill your Indian home city
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#10B981] shrink-0" />
                One-click shareable /trip/ permalinks
              </li>
            </ul>
          </div>

          <p className="text-[11px] font-medium text-white/60">
            Your Budget. Your Interests. Your Perfect Day.
          </p>
        </div>

        {/* Right Panel: Crisp Form Card */}
        <div className="md:col-span-7 p-6 sm:p-9 space-y-5">
          <div>
            <h2 className="font-display font-extrabold text-2xl sm:text-3xl text-[#14141A]">
              {mode === 'login' ? 'Welcome back' : 'Create your SAFAR account'}
            </h2>
            <p className="text-sm text-[#595053] mt-1">
              {pendingActionNote ||
                (mode === 'login'
                  ? 'Log in to access your saved Indian day-trip dossiers.'
                  : 'Keep your current itinerary intact and save favourite routes.')}
            </p>
          </div>

          {/* Mode Toggle */}
          <div className="grid grid-cols-2 gap-1.5 p-1 rounded-full bg-[#FAFAFC] border border-zinc-200">
            <button
              type="button"
              onClick={() => {
                setMode('login');
                setError(null);
              }}
              className={`py-2 rounded-full text-xs font-semibold transition-all ${
                mode === 'login' ? 'bg-[#6C10BC] text-white shadow-sm' : 'text-[#595053]'
              }`}
            >
              Log In
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('signup');
                setError(null);
              }}
              className={`py-2 rounded-full text-xs font-semibold transition-all ${
                mode === 'signup' ? 'bg-[#6C10BC] text-white shadow-sm' : 'text-[#595053]'
              }`}
            >
              Create Account
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'signup' && (
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-[#595053]">Full Name</label>
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="e.g. Rhea Sen"
                  className="w-full px-4 py-2.5 rounded-xl bg-[#FAFAFC] border border-zinc-200 text-sm font-medium focus:bg-white focus:outline-none focus:border-[#6C10BC]"
                />
              </div>
            )}

            <div className="space-y-1.5">
              <label className="block text-xs font-semibold text-[#595053]">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full px-4 py-2.5 rounded-xl bg-[#FAFAFC] border border-zinc-200 text-sm font-medium focus:bg-white focus:outline-none focus:border-[#6C10BC]"
              />
            </div>

            <div className="space-y-1.5">
              <label className="block text-xs font-semibold text-[#595053]">
                Password {mode === 'signup' && <span className="text-[#71717A]">(min 8 chars)</span>}
              </label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full px-4 py-2.5 pr-10 rounded-xl bg-[#FAFAFC] border border-zinc-200 text-sm font-medium focus:bg-white focus:outline-none focus:border-[#6C10BC]"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((v) => !v)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-[#71717A] hover:text-[#14141A]"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            {mode === 'signup' && (
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-[#595053]">
                  Home City <span className="text-[#71717A]">(Optional)</span>
                </label>
                <input
                  type="text"
                  value={homeCity}
                  onChange={(e) => setHomeCity(e.target.value)}
                  placeholder="e.g. Jaipur, Bengaluru, Pune"
                  className="w-full px-4 py-2.5 rounded-xl bg-[#FAFAFC] border border-zinc-200 text-sm font-medium focus:bg-white focus:outline-none focus:border-[#6C10BC]"
                />
              </div>
            )}

            {error && (
              <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-semibold text-[#EF4444]">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full py-3 rounded-full bg-[#6C10BC] hover:bg-[#560C96] text-white font-semibold text-sm flex items-center justify-center gap-2 transition-colors"
            >
              {submitting && <Loader2 className="w-4 h-4 animate-spin" />}
              <span>{mode === 'login' ? 'Log In to SAFAR' : 'Create Account'}</span>
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
