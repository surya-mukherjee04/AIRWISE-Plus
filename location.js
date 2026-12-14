/**
 * services/location.js
 * Wraps expo-location: requests permission, gets current GPS position.
 * Falls back to Kolkata city-center coordinates (with a flag) if
 * permission is denied or location is unavailable — so the app keeps
 * working for demo purposes (section 20).
 */

import * as Location from 'expo-location';

export const KOLKATA_FALLBACK = { latitude: 22.5726, longitude: 88.3639 };

export async function getCurrentLocation() {
  try {
    const { status } = await Location.requestForegroundPermissionsAsync();
    if (status !== 'granted') {
      return { ...KOLKATA_FALLBACK, isFallback: true, reason: 'permission_denied' };
    }
    const position = await Location.getCurrentPositionAsync({
      accuracy: Location.Accuracy.Balanced,
    });
    return {
      latitude: position.coords.latitude,
      longitude: position.coords.longitude,
      isFallback: false,
    };
  } catch (e) {
    return { ...KOLKATA_FALLBACK, isFallback: true, reason: e.message };
  }
}

export async function geocodeAddress(address) {
  try {
    const results = await Location.geocodeAsync(address);
    if (results && results.length > 0) {
      return { latitude: results[0].latitude, longitude: results[0].longitude };
    }
    return null;
  } catch (e) {
    return null;
  }
}
