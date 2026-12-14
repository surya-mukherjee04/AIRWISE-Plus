/**
 * screens/HomeDashboardScreen.js
 * Screen 2 (spec section 7): current location, AQI, PM2.5/PM10/NO2,
 * temperature, humidity, fog level, AIRWISE risk score, and action
 * buttons (Find Safe Route / View Air Quality / View Fog Conditions).
 */

import React, { useEffect, useCallback } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, RefreshControl, ActivityIndicator } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useApp } from '../context/AppContext';
import { colors, spacing, radius, typography, riskColor } from '../theme/colors';
import StatCard from '../components/StatCard';
import RiskBadge from '../components/RiskBadge';

export default function HomeDashboardScreen({ navigation }) {
  const { location, conditions, loadingConditions, error, initialize, refreshConditions } = useApp();

  useEffect(() => {
    if (!conditions) initialize();
  }, []);

  const onRefresh = useCallback(() => {
    refreshConditions();
  }, [refreshConditions]);

  const aqi = conditions?.aqi;
  const fog = conditions?.fog;
  const risk = conditions?.airwise_risk;
  const readings = conditions?.readings;

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
      refreshControl={<RefreshControl refreshing={loadingConditions} onRefresh={onRefresh} tintColor={colors.primary} />}
    >
      <View style={styles.headerRow}>
        <View>
          <Text style={styles.greeting}>AIRWISE+</Text>
          <View style={styles.locationRow}>
            <Ionicons name="location" size={14} color={colors.textMuted} />
            <Text style={styles.locationText}>
              {location ? `${location.latitude.toFixed(3)}, ${location.longitude.toFixed(3)}` : 'Locating…'}
              {location?.isFallback ? '  (demo location)' : ''}
            </Text>
          </View>
        </View>
        {loadingConditions && <ActivityIndicator color={colors.primary} />}
      </View>

      {error ? (
        <View style={styles.errorBox}>
          <Ionicons name="alert-circle" size={18} color={colors.statusHigh} />
          <Text style={styles.errorText}>{error}</Text>
        </View>
      ) : null}

      {/* Big risk summary card */}
      <View style={styles.riskCard}>
        <View style={{ flex: 1 }}>
          <Text style={styles.riskCardLabel}>AIRWISE Environmental Risk</Text>
          <Text style={styles.riskCardValue}>{risk ? risk.risk_category : '—'}</Text>
          <Text style={styles.riskCardAdvisory}>{risk?.advisory}</Text>
        </View>
        {risk && (
          <View style={[styles.riskScoreCircle, { borderColor: riskColor(risk.risk_category) }]}>
            <Text style={[styles.riskScoreText, { color: riskColor(risk.risk_category) }]}>
              {Math.round(risk.airwise_risk_score)}
            </Text>
          </View>
        )}
      </View>

      {/* AQI / Fog quick summary */}
      <View style={styles.summaryRow}>
        <View style={styles.summaryCard}>
          <Text style={styles.summaryLabel}>AQI</Text>
          <Text style={styles.summaryValue}>{aqi ? Math.round(aqi.predicted_aqi) : '—'}</Text>
          {aqi && <RiskBadge label={aqi.category} size="sm" />}
        </View>
        <View style={styles.summaryCard}>
          <Text style={styles.summaryLabel}>Fog</Text>
          <Text style={styles.summaryValue}>{fog ? fog.category : '—'}</Text>
          {fog && <RiskBadge label={fog.category} size="sm" />}
        </View>
      </View>

      {/* Detailed readings grid */}
      <Text style={styles.sectionTitle}>Live Readings</Text>
      <View style={styles.statsGrid}>
        <StatCard icon="cloud" label="PM2.5" value={readings ? Math.round(readings.pm2_5) : '—'} unit="µg/m³" color={colors.primary} />
        <StatCard icon="cloud-outline" label="PM10" value={readings ? Math.round(readings.pm10) : '—'} unit="µg/m³" color={colors.primary} />
        <StatCard icon="flask" label="NO₂" value={readings ? Math.round(readings.no2) : '—'} unit="µg/m³" color={colors.accentDark} />
        <StatCard icon="thermometer" label="Temperature" value={readings ? readings.temperature : '—'} unit="°C" color={colors.statusModerate} />
        <StatCard icon="water" label="Humidity" value={readings ? Math.round(readings.humidity) : '—'} unit="%" color={colors.primaryDark} />
        <StatCard icon="eye" label="Fog Level" value={fog ? fog.predicted_fog_amount.toFixed(2) : '—'} unit="" color={colors.accent} />
      </View>

      {/* Action buttons */}
      <Text style={styles.sectionTitle}>Quick Actions</Text>
      <TouchableOpacity style={styles.actionButtonPrimary} onPress={() => navigation.navigate('SmartRoute')}>
        <Ionicons name="navigate" size={18} color={colors.textOnPrimary} />
        <Text style={styles.actionButtonPrimaryText}>Find Safe Route</Text>
      </TouchableOpacity>
      <View style={styles.actionRow}>
        <TouchableOpacity style={styles.actionButtonSecondary} onPress={() => navigation.navigate('AirQuality')}>
          <Ionicons name="analytics" size={17} color={colors.primary} />
          <Text style={styles.actionButtonSecondaryText}>View Air Quality</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.actionButtonSecondary} onPress={() => navigation.navigate('Fog')}>
          <Ionicons name="cloud" size={17} color={colors.primary} />
          <Text style={styles.actionButtonSecondaryText}>View Fog Conditions</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.lg, paddingBottom: spacing.xxl },
  headerRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: spacing.lg },
  greeting: { ...typography.h1, color: colors.textPrimary },
  locationRow: { flexDirection: 'row', alignItems: 'center', marginTop: 4, gap: 4 },
  locationText: { ...typography.caption, color: colors.textMuted },
  errorBox: {
    flexDirection: 'row', alignItems: 'center', gap: spacing.sm,
    backgroundColor: '#FEF2F2', borderRadius: radius.sm, padding: spacing.sm, marginBottom: spacing.md,
  },
  errorText: { ...typography.caption, color: colors.statusHigh, flex: 1 },
  riskCard: {
    flexDirection: 'row', alignItems: 'center', backgroundColor: colors.surface,
    borderRadius: radius.lg, padding: spacing.lg, marginBottom: spacing.lg,
    borderWidth: 1, borderColor: colors.border,
  },
  riskCardLabel: { ...typography.caption, color: colors.textMuted },
  riskCardValue: { ...typography.h1, color: colors.textPrimary, marginTop: 2 },
  riskCardAdvisory: { ...typography.caption, color: colors.textSecondary, marginTop: spacing.xs },
  riskScoreCircle: {
    width: 60, height: 60, borderRadius: 30, borderWidth: 3,
    alignItems: 'center', justifyContent: 'center', marginLeft: spacing.md,
  },
  riskScoreText: { ...typography.bodyBold, fontSize: 20 },
  summaryRow: { flexDirection: 'row', gap: spacing.md, marginBottom: spacing.lg },
  summaryCard: {
    flex: 1, backgroundColor: colors.surfaceAlt, borderRadius: radius.md,
    padding: spacing.md, alignItems: 'flex-start', gap: 4,
  },
  summaryLabel: { ...typography.caption, color: colors.textMuted },
  summaryValue: { ...typography.h2, color: colors.textPrimary },
  sectionTitle: { ...typography.h3, color: colors.textPrimary, marginBottom: spacing.md, marginTop: spacing.sm },
  statsGrid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  actionButtonPrimary: {
    flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: spacing.sm,
    backgroundColor: colors.primary, borderRadius: radius.md, paddingVertical: spacing.md, marginBottom: spacing.md,
  },
  actionButtonPrimaryText: { ...typography.bodyBold, color: colors.textOnPrimary },
  actionRow: { flexDirection: 'row', gap: spacing.md },
  actionButtonSecondary: {
    flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: spacing.xs,
    backgroundColor: colors.surface, borderRadius: radius.md, paddingVertical: spacing.md,
    borderWidth: 1, borderColor: colors.primary,
  },
  actionButtonSecondaryText: { ...typography.caption, fontWeight: '700', color: colors.primary },
});
