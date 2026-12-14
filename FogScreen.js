/**
 * screens/FogScreen.js
 * Screen 11 (spec section 11): current & predicted fog value, category,
 * temperature/humidity context, and a visibility travel advisory.
 * Does not claim exact visibility distance (no such data exists).
 */

import React, { useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, ActivityIndicator } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useApp } from '../context/AppContext';
import { colors, spacing, radius, typography, riskColor } from '../theme/colors';
import RiskBadge from '../components/RiskBadge';
import StatCard from '../components/StatCard';

export default function FogScreen() {
  const { conditions, loadingConditions, initialize } = useApp();

  useEffect(() => {
    if (!conditions) initialize();
  }, []);

  const fog = conditions?.fog;
  const readings = conditions?.readings;

  const advisoryFor = (category) => {
    switch (category) {
      case 'LOW':
        return 'Visibility conditions look favorable for travel.';
      case 'MODERATE':
        return 'Some reduction in visibility possible. Drive with normal caution.';
      case 'HIGH':
        return 'Reduced visibility may increase travel risk. Consider an alternative route where available.';
      case 'VERY HIGH':
        return 'Significantly reduced visibility likely. Delay non-essential travel if possible, and prefer the lowest-fog-risk route.';
      default:
        return '';
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>Fog Conditions</Text>

      {loadingConditions && !fog ? (
        <ActivityIndicator color={colors.primary} style={{ marginTop: spacing.xxl }} />
      ) : (
        <>
          <View style={styles.mainCard}>
            <Ionicons
              name="cloud"
              size={40}
              color={fog ? riskColor(fog.category) : colors.textMuted}
            />
            <Text style={styles.fogLevel}>{fog ? fog.category : '—'}</Text>
            <Text style={styles.fogLabel}>Fog Level</Text>
            {fog && (
              <Text style={styles.fogPercent}>
                Raw sensor value: {fog.predicted_fog_amount.toFixed(2)}
              </Text>
            )}
          </View>

          <View style={styles.visibilityCard}>
            <View style={styles.visibilityHeader}>
              <Ionicons name="eye" size={16} color={colors.textMuted} />
              <Text style={styles.visibilityLabel}>Visibility Risk</Text>
            </View>
            {fog && <RiskBadge label={fog.category} />}
          </View>

          <View style={styles.advisoryBox}>
            <Text style={styles.advisoryTitle}>Travel Advisory</Text>
            <Text style={styles.advisoryText}>
              "{fog ? advisoryFor(fog.category) : ''}"
            </Text>
            <Text style={styles.advisoryDisclaimer}>
              Note: exact visibility distance is not measured by this prototype's
              sensors/dataset — this is a category-level estimate only.
            </Text>
          </View>

          <Text style={styles.sectionTitle}>Contributing Factors</Text>
          <View style={styles.statsGrid}>
            <StatCard icon="thermometer" label="Temperature" value={readings ? readings.temperature : '—'} unit="°C" color={colors.statusModerate} />
            <StatCard icon="water" label="Humidity" value={readings ? Math.round(readings.humidity) : '—'} unit="%" color={colors.primaryDark} />
          </View>
        </>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.lg, paddingBottom: spacing.xxl },
  title: { ...typography.h1, color: colors.textPrimary, marginBottom: spacing.lg },
  mainCard: {
    alignItems: 'center', backgroundColor: colors.surface, borderRadius: radius.lg,
    padding: spacing.xl, borderWidth: 1, borderColor: colors.border, marginBottom: spacing.lg,
  },
  fogLevel: { ...typography.h1, color: colors.textPrimary, marginTop: spacing.sm },
  fogLabel: { ...typography.caption, color: colors.textMuted, marginTop: 2 },
  fogPercent: { ...typography.caption, color: colors.textSecondary, marginTop: spacing.sm },
  visibilityCard: {
    flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center',
    backgroundColor: colors.surface, borderRadius: radius.md, padding: spacing.md,
    borderWidth: 1, borderColor: colors.border, marginBottom: spacing.lg,
  },
  visibilityHeader: { flexDirection: 'row', alignItems: 'center', gap: spacing.xs },
  visibilityLabel: { ...typography.bodyBold, color: colors.textPrimary },
  advisoryBox: {
    backgroundColor: colors.surfaceAlt, borderRadius: radius.md, padding: spacing.lg,
    marginBottom: spacing.lg, borderLeftWidth: 4, borderLeftColor: colors.primary,
  },
  advisoryTitle: { ...typography.bodyBold, color: colors.textPrimary, marginBottom: spacing.xs },
  advisoryText: { ...typography.body, color: colors.textSecondary, fontStyle: 'italic', lineHeight: 20 },
  advisoryDisclaimer: { ...typography.caption, color: colors.textMuted, marginTop: spacing.sm, lineHeight: 16 },
  sectionTitle: { ...typography.h3, color: colors.textPrimary, marginBottom: spacing.md },
  statsGrid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
});
