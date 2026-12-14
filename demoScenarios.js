/**
 * data/demoScenarios.js
 * Section 20 — DEMO MODE scenarios for presentation without live backend
 * dependency on real network conditions. These are illustrative fixed
 * inputs you can paste into /api/predict or /api/risk during a live demo
 * to reliably show each combination described in the spec.
 *
 * NOTE: these are demo/presentation inputs, not measured readings.
 */

export const DEMO_SCENARIOS = [
  {
    id: 'scenario-1',
    title: 'Low AQI + Low Fog → Safe Route',
    description: 'Clean-air, clear-visibility conditions. Expect a LOW AIRWISE risk score and a straightforward BEST ROUTE recommendation.',
    input: {
      pm2_5: 25, pm10: 45, no2: 12, temperature: 27, humidity: 45,
    },
  },
  {
    id: 'scenario-2',
    title: 'High AQI + Low Fog → Pollution-aware route',
    description: 'Elevated pollution but clear visibility. Expect route scoring to weight pollution heavily even though fog risk is low.',
    input: {
      pm2_5: 180, pm10: 300, no2: 70, temperature: 28, humidity: 40,
    },
  },
  {
    id: 'scenario-3',
    title: 'Low AQI + High Fog → Fog-aware route',
    description: 'Clean air but poor visibility (typical winter morning). Expect fog risk to dominate route scoring.',
    input: {
      pm2_5: 40, pm10: 70, no2: 15, temperature: 12, humidity: 92,
    },
  },
  {
    id: 'scenario-4',
    title: 'High AQI + High Fog → High environmental risk',
    description: 'Worst-case winter morning: heavy pollution and dense fog together. Expect VERY HIGH AIRWISE risk and strong route-avoidance signals.',
    input: {
      pm2_5: 220, pm10: 350, no2: 85, temperature: 10, humidity: 90,
    },
  },
];
