/**
 * context/AppContext.js
 * Lightweight app-wide state: current GPS location + latest fetched
 * environmental conditions, shared across screens so the user doesn't
 * re-fetch/re-request permission on every tab switch.
 */

import React, { createContext, useContext, useState, useCallback } from 'react';
import { getCurrentLocation } from '../services/location';
import AirwiseAPI from '../services/api';

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [location, setLocation] = useState(null);
  const [conditions, setConditions] = useState(null);
  const [loadingConditions, setLoadingConditions] = useState(false);
  const [error, setError] = useState(null);

  const refreshLocation = useCallback(async () => {
    const loc = await getCurrentLocation();
    setLocation(loc);
    return loc;
  }, []);

  const refreshConditions = useCallback(async (loc) => {
    const useLoc = loc || location;
    setLoadingConditions(true);
    setError(null);
    try {
      const lat = useLoc?.latitude ?? 22.5726;
      const lon = useLoc?.longitude ?? 88.3639;
      const data = await AirwiseAPI.getCurrentConditions(lat, lon);
      setConditions(data);
      return data;
    } catch (e) {
      setError(e.message);
      return null;
    } finally {
      setLoadingConditions(false);
    }
  }, [location]);

  const initialize = useCallback(async () => {
    const loc = await refreshLocation();
    await refreshConditions(loc);
  }, [refreshLocation, refreshConditions]);

  return (
    <AppContext.Provider
      value={{
        location,
        conditions,
        loadingConditions,
        error,
        refreshLocation,
        refreshConditions,
        initialize,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}
