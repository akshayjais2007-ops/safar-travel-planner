import React, { useCallback, useEffect, useState } from 'react';
import { CheckCircle2, X } from 'lucide-react';
import { api } from './api/client';
import { AuthModal } from './components/AuthModal';
import { CompareSection } from './components/CompareSection';
import { ExploreCities } from './components/ExploreCities';
import { FaqSection } from './components/FaqSection';
import { Footer } from './components/Footer';
import { Hero } from './components/Hero';
import { HowItWorks } from './components/HowItWorks';
import { ItineraryDashboard } from './components/ItineraryDashboard';
import { Navbar } from './components/Navbar';
import { PlannerForm } from './components/PlannerForm';
import { SavedTripsDrawer } from './components/SavedTripsDrawer';
import type { HeroShowcaseCard } from './data/circuits';
import type {
  ItineraryResponse,
  SavedTripSummary,
  TripRequest,
  UserProfile,
} from './types/safar';

const DEFAULT_FORM: TripRequest = {
  total_budget: 1500,
  city: 'Jaipur',
  starting_area: 'C-Scheme',
  destination_area: 'Walled City',
  explore_nearby: false,
  interests: ['Historical places', 'Food exploration', 'Shopping'],
  group_size: 1,
  duration_type: 'full_day',
  custom_hours: 7,
  start_time: '08:30',
  end_time: '20:30',
  transit_preferences: ['Auto-rickshaw', 'Walking', 'Metro'],
};

export const App: React.FC = () => {
  const [formState, setFormState] = useState<TripRequest>(DEFAULT_FORM);
  const [itinerary, setItinerary] = useState<ItineraryResponse | null>(null);
  const [loadingPlan, setLoadingPlan] = useState(false);
  const [planError, setPlanError] = useState<string | null>(null);
  const [busyAction, setBusyAction] = useState<string | null>(null);

  const [user, setUser] = useState<UserProfile | null>(null);
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [authMode, setAuthMode] = useState<'login' | 'signup'>('login');
  const [pendingFavoriteTripId, setPendingFavoriteTripId] = useState<string | null>(null);

  const [drawerOpen, setDrawerOpen] = useState(false);
  const [savedTrips, setSavedTrips] = useState<SavedTripSummary[]>([]);
  const [loadingSaved, setLoadingSaved] = useState(false);

  const [toast, setToast] = useState<string | null>(null);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    window.setTimeout(() => {
      setToast((prev) => (prev === msg ? null : prev));
    }, 3600);
  }, []);

  const refreshFavorites = useCallback(async () => {
    setLoadingSaved(true);
    try {
      const list = await api.getFavorites();
      setSavedTrips(list);
    } catch {
      setSavedTrips([]);
    } finally {
      setLoadingSaved(false);
    }
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const me = await api.getMe();
        setUser(me);
        if (me.home_city) {
          setFormState((prev) => ({ ...prev, city: me.home_city || prev.city }));
        }
      } catch {
        setUser(null);
      }

      const path = window.location.pathname;
      if (path === '/login') {
        setAuthMode('login');
        setAuthModalOpen(true);
      } else if (path === '/signup') {
        setAuthMode('signup');
        setAuthModalOpen(true);
      } else if (path.startsWith('/trip/')) {
        const tripId = decodeURIComponent(path.replace('/trip/', '').split('/')[0]);
        if (tripId) {
          try {
            const loaded = await api.getTrip(tripId);
            setItinerary(loaded);
            setFormState(loaded.request_payload);
            window.setTimeout(() => {
              document.getElementById('itinerary')?.scrollIntoView({ behavior: 'smooth' });
            }, 150);
          } catch {
            showToast('Shared trip link was not found.');
          }
        }
      }
    })();
  }, [showToast]);

  const handlePlanSubmit = async (req: TripRequest) => {
    setLoadingPlan(true);
    setPlanError(null);
    try {
      const data = await api.planTrip(req);
      setItinerary(data);
      window.history.replaceState(null, '', `/trip/${data.trip_id}`);
      window.setTimeout(() => {
        document.getElementById('itinerary')?.scrollIntoView({ behavior: 'smooth' });
      }, 80);
    } catch (err) {
      setPlanError(err instanceof Error ? err.message : 'Unable to generate itinerary.');
    } finally {
      setLoadingPlan(false);
    }
  };

  const handleSelectCircuit = (circuit: HeroShowcaseCard) => {
    setFormState((prev) => ({
      ...prev,
      total_budget: circuit.budget,
      city: circuit.city,
      starting_area: circuit.startingArea,
      destination_area: circuit.locality,
      explore_nearby: false,
      duration_type: circuit.durationType,
      interests: circuit.interests,
      transit_preferences: circuit.transitPreferences,
    }));
    showToast(`Loaded ${circuit.city} (${circuit.title}) into Planner!`);
    document.getElementById('planner')?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleRegenerate = async () => {
    if (!itinerary) return;
    setBusyAction('regenerate');
    try {
      const nextSeed = (itinerary.request_payload.variation_seed || 0) + 1;
      const data = await api.planTrip({
        ...itinerary.request_payload,
        variation_seed: nextSeed,
      });
      setItinerary(data);
      window.history.replaceState(null, '', `/trip/${data.trip_id}`);
      showToast('Generated a fresh day-trip variation!');
    } catch (err) {
      showToast(err instanceof Error ? err.message : 'Could not regenerate trip.');
    } finally {
      setBusyAction(null);
    }
  };

  const handleSwapStop = async (stopOrder: number) => {
    if (!itinerary) return;
    setBusyAction(`swap-${stopOrder}`);
    try {
      const updated = await api.swapStop(itinerary.trip_id, stopOrder);
      setItinerary(updated);
      showToast(`Swapped stop #${stopOrder} & recalculated ₹ math.`);
    } catch (err) {
      showToast(err instanceof Error ? err.message : 'Could not swap stop.');
    } finally {
      setBusyAction(null);
    }
  };

  const handleRescueBudget = async (
    actionType: 'cheaper_dining' | 'cheaper_transit' | 'swap_paid_stop' | 'full_rescue',
    targetStopOrder?: number | null
  ) => {
    if (!itinerary) return;
    setBusyAction(actionType);
    try {
      const updated = await api.rescueBudget(itinerary.trip_id, actionType, targetStopOrder);
      setItinerary(updated);
      showToast('Budget updated with cheaper local alternatives!');
    } catch (err) {
      showToast(err instanceof Error ? err.message : 'Could not apply budget rescue.');
    } finally {
      setBusyAction(null);
    }
  };

  const handleRebudget = async (newBudget: number) => {
    if (!itinerary) return;
    setBusyAction('rebudget');
    try {
      const updated = await api.rebudgetTrip(itinerary.trip_id, newBudget);
      setItinerary(updated);
      setFormState((prev) => ({ ...prev, total_budget: newBudget }));
      showToast(`Budget updated to ₹${newBudget.toLocaleString('en-IN')}.`);
    } catch (err) {
      showToast(err instanceof Error ? err.message : 'Failed to update budget.');
    } finally {
      setBusyAction(null);
    }
  };

  const handleToggleFavorite = async () => {
    if (!itinerary) return;
    if (!user) {
      setPendingFavoriteTripId(itinerary.trip_id);
      setAuthMode('login');
      setAuthModalOpen(true);
      return;
    }
    setBusyAction('favorite');
    try {
      const updated = await api.toggleFavorite(itinerary.trip_id, !itinerary.is_favorite);
      setItinerary(updated);
      const me = await api.getMe();
      setUser(me);
      showToast(
        updated.is_favorite ? 'Trip saved to your SAFAR account!' : 'Removed from saved trips.'
      );
    } catch (err) {
      showToast(err instanceof Error ? err.message : 'Could not save trip.');
    } finally {
      setBusyAction(null);
    }
  };

  const handleShare = async () => {
    if (!itinerary) return;
    const shareUrl = `${window.location.origin}/trip/${itinerary.trip_id}`;
    try {
      await navigator.clipboard.writeText(shareUrl);
      showToast(`Copied shareable link: /trip/${itinerary.trip_id}`);
    } catch {
      showToast(`Share URL: ${shareUrl}`);
    }
  };

  const handleAuthSuccess = async (loggedInUser: UserProfile) => {
    setUser(loggedInUser);
    setAuthModalOpen(false);
    if (window.location.pathname === '/login' || window.location.pathname === '/signup') {
      window.history.replaceState(null, '', '/');
    }
    if (loggedInUser.home_city) {
      setFormState((prev) => ({ ...prev, city: loggedInUser.home_city || prev.city }));
    }

    if (pendingFavoriteTripId) {
      const tid = pendingFavoriteTripId;
      setPendingFavoriteTripId(null);
      try {
        const updated = await api.toggleFavorite(tid, true);
        setItinerary(updated);
        const refreshed = await api.getMe();
        setUser(refreshed);
        showToast(`Welcome ${loggedInUser.full_name.split(' ')[0]}! Trip saved automatically.`);
        return;
      } catch {
        // ignore if trip missing
      }
    }

    showToast(`Signed in as ${loggedInUser.full_name}.`);
  };

  const handleLogout = async () => {
    await api.logout();
    setUser(null);
    setSavedTrips([]);
    if (itinerary) {
      setItinerary({ ...itinerary, is_favorite: false });
    }
    showToast('Logged out cleanly.');
  };

  const handleUpdateHomeCity = async (city: string) => {
    const updated = await api.updateProfile({ home_city: city });
    setUser(updated);
    if (updated.home_city) {
      setFormState((prev) => ({ ...prev, city: updated.home_city || prev.city }));
    }
    showToast(updated.home_city ? `Home city updated to ${updated.home_city}.` : 'Home city cleared.');
  };

  const handleOpenSavedDrawer = async () => {
    setDrawerOpen(true);
    if (user) {
      await refreshFavorites();
    }
  };

  const handleLoadSavedTrip = async (tripId: string) => {
    try {
      const loaded = await api.getTrip(tripId);
      setItinerary(loaded);
      setFormState(loaded.request_payload);
      setDrawerOpen(false);
      window.history.replaceState(null, '', `/trip/${tripId}`);
      window.setTimeout(() => {
        document.getElementById('itinerary')?.scrollIntoView({ behavior: 'smooth' });
      }, 100);
    } catch {
      showToast('Could not load trip.');
    }
  };

  const handleDeleteSavedTrip = async (tripId: string) => {
    try {
      await api.deleteTrip(tripId);
      setSavedTrips((prev) => prev.filter((t) => t.trip_id !== tripId));
      const me = await api.getMe();
      setUser(me);
      if (itinerary?.trip_id === tripId) {
        setItinerary(null);
      }
      showToast('Trip deleted.');
    } catch {
      showToast('Could not delete trip.');
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar
        user={user}
        onOpenAuth={(mode) => {
          setPendingFavoriteTripId(null);
          setAuthMode(mode);
          setAuthModalOpen(true);
        }}
        onOpenSavedDrawer={handleOpenSavedDrawer}
        onLogout={handleLogout}
        onUpdateHomeCity={handleUpdateHomeCity}
      />

      <main className="flex-1">
        <Hero onSelectCircuit={handleSelectCircuit} />
        <PlannerForm
          formState={formState}
          onChange={setFormState}
          onSubmit={handlePlanSubmit}
          loading={loadingPlan}
          error={planError}
        />

        {itinerary && (
          <ItineraryDashboard
            itinerary={itinerary}
            busyAction={busyAction}
            onRegenerate={handleRegenerate}
            onSwapStop={handleSwapStop}
            onRescueBudget={handleRescueBudget}
            onRebudget={handleRebudget}
            onToggleFavorite={handleToggleFavorite}
            onShare={handleShare}
          />
        )}

        <ExploreCities onSelectCircuit={handleSelectCircuit} />
        <CompareSection />
        <HowItWorks />
        <FaqSection />
      </main>

      <Footer
        user={user}
        onOpenAuth={(mode) => {
          setAuthMode(mode);
          setAuthModalOpen(true);
        }}
      />

      <AuthModal
        open={authModalOpen}
        initialMode={authMode}
        pendingActionNote={
          pendingFavoriteTripId
            ? 'Log in or create an account to save your current trip—we will save it automatically.'
            : null
        }
        onClose={() => {
          setAuthModalOpen(false);
          setPendingFavoriteTripId(null);
          if (window.location.pathname === '/login' || window.location.pathname === '/signup') {
            window.history.replaceState(null, '', '/');
          }
        }}
        onSuccess={handleAuthSuccess}
      />

      <SavedTripsDrawer
        open={drawerOpen}
        user={user}
        trips={savedTrips}
        loading={loadingSaved}
        onClose={() => setDrawerOpen(false)}
        onLoadTrip={handleLoadSavedTrip}
        onDeleteTrip={handleDeleteSavedTrip}
        onOpenAuth={() => {
          setAuthMode('login');
          setAuthModalOpen(true);
        }}
      />

      {/* Toast Notification */}
      {toast && (
        <div className="no-print fixed bottom-6 right-6 z-50 max-w-sm bg-[#0F071A] text-white border border-[#6C10BC] shadow-vedamLg rounded-2xl px-4 py-3 flex items-center gap-3">
          <CheckCircle2 className="w-5 h-5 text-[#10B981] shrink-0" />
          <p className="text-xs sm:text-sm font-medium flex-1">{toast}</p>
          <button
            type="button"
            onClick={() => setToast(null)}
            className="text-white/60 hover:text-white"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  );
};

export default App;
