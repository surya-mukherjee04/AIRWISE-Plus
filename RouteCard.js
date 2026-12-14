/**
 * components/RouteCard.js
 * Route comparison card matching spec section 9's example format:
 *   ROUTE A — 8.2km / 22min — AQI: HIGH — Fog: HIGH — Energy: POOR — NOT RECOMMENDED
 *   ROUTE B ⭐ — 9.1km / 24min — AQI: LOW — Fog: LOW — Energy: GOOD — RECOMMENDED
 */

import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, spacing, radius, typography, riskColor } from '../theme/colors';

function MiniStat({ label, value, color }) {
  return (
    <View style={styles.miniStat}>
      <Text style={styles.miniLabel}>{label}</Text>
      <Text style={[styles.miniValue, color ? { color } : null]}>{value}</Text>
    </View>
  );
}

export default function RouteCard({ route }) {
  const recommended = route.is_recommended;
  const badgeColor = recommended
    ? colors.statusGood
    : route.recommendation_label === 'AVOID'
      ? colors.statusHigh
      : colors.statusModerate;

  return (
    <View style={[styles.card, recommended && styles.cardRecommended]}>
      <View style={styles.headerRow}>
        <View style={styles.titleRow}>
          <Text style={styles.title}>ROUTE {route.route_label}</Text>
          {recommended && <Ionicons name="star" size={16} color={colors.statusGood} style={{ marginLeft: 6 }} />}
        </View>
        <View style={[styles.pill, { backgroundColor: badgeColor + '22', borderColor: badgeColor }]}>
          <Text style={[styles.pillText, { color: badgeColor }]}>{route.recommendation_label}</Text>
        </View>
      </View>

      <Text style={styles.distanceTime}>
        {route.distance_km} km · {route.duration_min} min
      </Text>

      <View style={styles.statsGrid}>
        <MiniStat label="AQI Exposure" value={route.aqi_exposure_level?.toUpperCase()} color={riskColor(route.aqi_exposure_level)} />
        <MiniStat label="Fog Risk" value={route.fog_risk_level} color={riskColor(route.fog_risk_level)} />
        <MiniStat label="Traffic" value={`${Math.round(route.traffic_factor * 100)}%`} />
        <MiniStat label="Energy" value={route.energy_efficiency} color={
          route.energy_efficiency === 'GOOD' ? colors.statusGood :
          route.energy_efficiency === 'POOR' ? colors.statusHigh : colors.statusModerate
        } />
      </View>

      {route.explanation ? (
        <Text style={styles.explanation}>{route.explanation}</Text>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    padding: spacing.lg,
    marginBottom: spacing.md,
    borderWidth: 1.5,
    borderColor: colors.border,
  },
  cardRecommended: {
    borderColor: colors.statusGood,
    backgroundColor: colors.surfaceAlt,
  },
  headerRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  titleRow: { flexDirection: 'row', alignItems: 'center' },
  title: { ...typography.h3, color: colors.textPrimary, letterSpacing: 0.5 },
  pill: { paddingHorizontal: spacing.sm, paddingVertical: 4, borderRadius: radius.round, borderWidth: 1 },
  pillText: { ...typography.caption, fontWeight: '700' },
  distanceTime: { ...typography.body, color: colors.textSecondary, marginTop: spacing.xs, marginBottom: spacing.md },
  statsGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm },
  miniStat: { flexBasis: '47%', backgroundColor: colors.background, borderRadius: radius.sm, padding: spacing.sm },
  miniLabel: { ...typography.caption, color: colors.textMuted },
  miniValue: { ...typography.bodyBold, color: colors.textPrimary, marginTop: 2 },
  explanation: { ...typography.body, fontSize: 13, color: colors.textSecondary, marginTop: spacing.md, lineHeight: 19 },
});
