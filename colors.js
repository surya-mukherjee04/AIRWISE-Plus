/**
 * theme/colors.js
 * AIRWISE+ design tokens — modern smart-city UI, green/blue/cyan
 * environmental visual language per project spec (section 6).
 */

export const colors = {
  // Core brand
  primary: '#0891B2',      // cyan-600
  primaryDark: '#0E7490',  // cyan-700
  primaryLight: '#67E8F9', // cyan-300
  accent: '#10B981',       // emerald-500 (green)
  accentDark: '#059669',   // emerald-600

  // Backgrounds
  background: '#F0FBFC',   // very light cyan tint
  surface: '#FFFFFF',
  surfaceAlt: '#ECFEFF',

  // Text
  textPrimary: '#0F172A',
  textSecondary: '#475569',
  textMuted: '#94A3B8',
  textOnPrimary: '#FFFFFF',

  // Status / risk levels
  statusGood: '#10B981',       // green
  statusModerate: '#F59E0B',   // amber
  statusPoor: '#F97316',       // orange
  statusHigh: '#EF4444',       // red
  statusVeryHigh: '#B91C1C',   // dark red

  border: '#E2E8F0',
  divider: '#F1F5F9',
  shadow: 'rgba(15, 23, 42, 0.08)',
};

export const riskColor = (category) => {
  switch ((category || '').toUpperCase()) {
    case 'LOW':
    case 'GOOD':
      return colors.statusGood;
    case 'MODERATE':
    case 'SATISFACTORY':
      return colors.statusModerate;
    case 'HIGH':
    case 'POOR':
      return colors.statusPoor;
    case 'VERY HIGH':
    case 'VERY POOR/SEVERE':
      return colors.statusVeryHigh;
    default:
      return colors.textMuted;
  }
};

export const spacing = {
  xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32,
};

export const radius = {
  sm: 8, md: 14, lg: 20, xl: 28, round: 999,
};

export const typography = {
  h1: { fontSize: 28, fontWeight: '800' },
  h2: { fontSize: 22, fontWeight: '700' },
  h3: { fontSize: 18, fontWeight: '700' },
  body: { fontSize: 15, fontWeight: '400' },
  bodyBold: { fontSize: 15, fontWeight: '600' },
  caption: { fontSize: 12, fontWeight: '500' },
  stat: { fontSize: 34, fontWeight: '800' },
};
