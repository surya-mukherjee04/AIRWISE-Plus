/**
 * services/api.js
 * AIRWISE+ backend API client.
 *
 * IMPORTANT: Set API_BASE_URL to your backend's address.
 *  - Android emulator talking to a backend on your dev machine: http://10.0.2.2:8000
 *  - iOS simulator: http://localhost:8000
 *  - Physical device: http://<your-computer-LAN-IP>:8000  (phone and computer
 *    must be on the same Wi-Fi network)
 *  - Deployed backend: https://your-deployed-backend.example.com
 */

import axios from 'axios';
import { Platform } from 'react-native';

const DEV_HOST = Platform.OS === 'android' ? '10.0.2.2' : 'localhost';

export const API_BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL || `http://${DEV_HOST}:8000`;

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 12000,
  headers: { 'Content-Type': 'application/json' },
});

client.interceptors.response.use(
  (res) => res,
  (err) => {
    const message =
      err.response?.data?.detail ||
      err.message ||
      'Network error — check that the AIRWISE+ backend is running and reachable.';
    return Promise.reject(new Error(message));
  }
);

export const AirwiseAPI = {
  healthCheck: () => client.get('/api/health').then((r) => r.data),

  getCurrentConditions: (lat, lon) =>
    client.get('/api/current-conditions', { params: { lat, lon } }).then((r) => r.data),

  predictAQI: (payload) => client.post('/api/predict/aqi', payload).then((r) => r.data),

  predictFog: (payload) => client.post('/api/predict/fog', payload).then((r) => r.data),

  getRisk: (aqi, fog_amount) =>
    client.post('/api/risk', { aqi, fog_amount }).then((r) => r.data),

  scoreRoutes: (payload) => client.post('/api/routes/score', payload).then((r) => r.data),

  getHistory: (limit = 20) =>
    client.get('/api/history', { params: { limit } }).then((r) => r.data),
};

export default AirwiseAPI;
