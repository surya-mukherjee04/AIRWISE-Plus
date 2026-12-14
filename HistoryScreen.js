/**
 * screens/HistoryScreen.js
 * Screen 13 (spec section 13): previous AQI/fog readings, route
 * searches, recommended routes, and risk scores. Backed by GET /api/history.
 */

import React, { useEffect, useState, useCallback } from 'react';
import { View, Text, StyleSheet, FlatList, RefreshControl, ActivityIndicator } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import AirwiseAPI from '../services/api';
import { colors, spacing, radius, typography, riskColor } from '../theme/colors';
import RiskBadge from '../components/RiskBadge';

const TABS = ['Readings', 'Risk Scores', 'Route Searches'];

export default function HistoryScreen() {
  const [activeTab, setActiveTab] = useState('Readings');
  const [data, setData] = useState({ readings: [], risk_scores: [], route_searches: [] });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await AirwiseAPI.getHistory(30);
      setData(result);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, []);

  const renderReading = ({ item }) => (
    <View style={styles.row}>
      <View style={styles.rowIcon}>
        <Ionicons name="cloud-outline" size={16} color={colors.primary} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={styles.rowTitle}>AQI {item.aqi != null ? Math.round(item.aqi) : '—'} · Fog {item.fog_amount != null ? Math.round(item.fog_amount * 100) + '%' : '—'}</Text>
        <Text style={styles.rowSub}>PM2.5 {Math.round(item.pm2_5)} · PM10 {Math.round(item.pm10)} · NO₂ {Math.round(item.no2)}</Text>
      </View>
      <Text style={styles.rowTime}>{formatTime(item.recorded_at)}</Text>
    </View>
  );

  const renderRisk = ({ item }) => (
    <View style={styles.row}>
      <View style={styles.rowIcon}>
        <Ionicons name="warning-outline" size={16} color={riskColor(item.risk_category)} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={styles.rowTitle}>Score {item.airwise_risk_score}</Text>
        <Text style={styles.rowSub}>AQI {item.aqi_value} · Fog {Math.round(item.fog_value * 100)}%</Text>
      </View>
      <RiskBadge label={item.risk_category} size="sm" />
    </View>
  );

  const renderRoute = ({ item }) => (
    <View style={styles.row}>
      <View style={styles.rowIcon}>
        <Ionicons name="navigate-outline" size={16} color={colors.primary} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={styles.rowTitle}>{item.origin_label || 'Origin'} → {item.dest_label || 'Destination'}</Text>
        <Text style={styles.rowSub}>
          {item.recommended_route ? `Recommended: Route ${item.recommended_route}` : 'No recommendation'} · {item.routing_source}
        </Text>
      </View>
      <Text style={styles.rowTime}>{formatTime(item.created_at)}</Text>
    </View>
  );

  const listFor = () => {
    if (activeTab === 'Readings') return { items: data.readings, render: renderReading, empty: 'No readings yet — visit the Home tab to fetch conditions.' };
    if (activeTab === 'Risk Scores') return { items: data.risk_scores, render: renderRisk, empty: 'No risk scores yet.' };
    return { items: data.route_searches, render: renderRoute, empty: 'No route searches yet — try Smart Route.' };
  };

  const { items, render, empty } = listFor();

  return (
    <View style={styles.container}>
      <Text style={styles.title}>History</Text>

      <View style={styles.tabRow}>
        {TABS.map((tab) => (
          <Text
            key={tab}
            onPress={() => setActiveTab(tab)}
            style={[styles.tab, activeTab === tab && styles.tabActive]}
          >
            {tab}
          </Text>
        ))}
      </View>

      {error && (
        <View style={styles.errorBox}>
          <Text style={styles.errorText}>{error}</Text>
        </View>
      )}

      <FlatList
        data={items}
        keyExtractor={(item, idx) => String(item.id ?? idx)}
        renderItem={render}
        contentContainerStyle={styles.listContent}
        refreshControl={<RefreshControl refreshing={loading} onRefresh={load} tintColor={colors.primary} />}
        ListEmptyComponent={
          !loading ? (
            <View style={styles.emptyState}>
              <Ionicons name="time-outline" size={40} color={colors.textMuted} />
              <Text style={styles.emptyText}>{empty}</Text>
            </View>
          ) : <ActivityIndicator color={colors.primary} style={{ marginTop: spacing.xl }} />
        }
      />
    </View>
  );
}

function formatTime(iso) {
  try {
    const d = new Date(iso);
    return d.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
  } catch {
    return '';
  }
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  title: { ...typography.h1, color: colors.textPrimary, marginBottom: spacing.md },
  tabRow: { flexDirection: 'row', gap: spacing.md, marginBottom: spacing.md },
  tab: {
    ...typography.caption, color: colors.textMuted, paddingVertical: spacing.xs,
    paddingHorizontal: spacing.sm, borderRadius: radius.round,
  },
  tabActive: { color: colors.primary, backgroundColor: colors.surfaceAlt, fontWeight: '700' },
  listContent: { paddingBottom: spacing.xxl },
  row: {
    flexDirection: 'row', alignItems: 'center', gap: spacing.sm,
    backgroundColor: colors.surface, borderRadius: radius.md, padding: spacing.md,
    marginBottom: spacing.sm, borderWidth: 1, borderColor: colors.border,
  },
  rowIcon: {
    width: 32, height: 32, borderRadius: 16, backgroundColor: colors.surfaceAlt,
    alignItems: 'center', justifyContent: 'center',
  },
  rowTitle: { ...typography.bodyBold, color: colors.textPrimary, fontSize: 14 },
  rowSub: { ...typography.caption, color: colors.textMuted, marginTop: 2 },
  rowTime: { ...typography.caption, color: colors.textMuted, fontSize: 11 },
  errorBox: { backgroundColor: '#FEF2F2', borderRadius: radius.sm, padding: spacing.sm, marginBottom: spacing.sm },
  errorText: { ...typography.caption, color: colors.statusHigh },
  emptyState: { alignItems: 'center', paddingVertical: spacing.xxl * 2, gap: spacing.md },
  emptyText: { ...typography.body, color: colors.textMuted, textAlign: 'center' },
});
