/**
 * screens/AirQualityScreen.js
 * Screen 10 (spec section 10): AQI, PM2.5, PM10, NO2, temperature,
 * humidity, AQI trend chart, and predicted AQI with trend direction.
 */

import React, { useEffect, useState, useCallback } from 'react';
import { View, Text, StyleSheet, ScrollView, Dimensions, ActivityIndicator, RefreshControl } from 'react-native';
import { LineChart } from 'react-native-chart-kit';
import { Ionicons } from '@expo/vector-icons';
import { useApp } from '../context/AppContext';
import AirwiseAPI from '../services/api';
import { colors, spacing, radius, typography, riskColor } from '../theme/colors';
import RiskBadge from '../components/RiskBadge';
import StatCard from '../components/StatCard';

const screenWidth = Dimensions.get('window').width;

export default function AirQualityScreen() {
  const { conditions, location } = useApp();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const loadHistory = useCallback(async () => {
    setLoading(true);
    try {
      const data = await AirwiseAPI.getHistory(20);
      setHistory(data.readings.slice().reverse());
    } catch (e) {
      // history is supplementary; fail quietly on this screen
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadHistory();
  }, [conditions]);

  const aqi = conditions?.aqi;
  const readings = conditions?.readings;

  const chartValues = history.filter((h) => h.aqi != null).map((h) => Math.round(h.aqi));
  const hasChartData = chartValues.length >= 2;

  // Simple trend: compare last reading to the one before it
  let trendLabel = 'Stable';
  let trendIcon = 'remove';
  if (chartValues.length >= 2) {
    const diff = chartValues[chartValues.length - 1] - chartValues[chartValues.length - 2];
    if (diff > 3) { trendLabel = 'Increasing'; trendIcon = 'trending-up'; }
    else if (diff < -3) { trendLabel = 'Decreasing'; trendIcon = 'trending-down'; }
  }

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
      refreshControl={<RefreshControl refreshing={loading} onRefresh={loadHistory} tintColor={colors.primary} />}
    >
      <Text style={styles.title}>Air Quality</Text>

      <View style={styles.currentCard}>
        <View>
          <Text style={styles.currentLabel}>Current AQI</Text>
          <Text style={styles.currentValue}>{aqi ? Math.round(aqi.predicted_aqi) : '—'}</Text>
          {aqi && <RiskBadge label={aqi.category} />}
        </View>
        <View style={styles.predictedBox}>
          <Text style={styles.predictedLabel}>Predicted (next)</Text>
          <View style={styles.trendRow}>
            <Text style={styles.predictedValue}>{aqi ? Math.round(aqi.predicted_aqi) : '—'}</Text>
            <Ionicons name={trendIcon} size={16} color={trendLabel === 'Increasing' ? colors.statusHigh : trendLabel === 'Decreasing' ? colors.statusGood : colors.textMuted} />
          </View>
          <Text style={styles.trendLabel}>{trendLabel}</Text>
        </View>
      </View>

      <Text style={styles.sectionTitle}>Pollutant Levels</Text>
      <View style={styles.statsGrid}>
        <StatCard icon="cloud" label="PM2.5" value={readings ? Math.round(readings.pm2_5) : '—'} unit="µg/m³" color={colors.primary} />
        <StatCard icon="cloud-outline" label="PM10" value={readings ? Math.round(readings.pm10) : '—'} unit="µg/m³" color={colors.primary} />
        <StatCard icon="flask" label="NO₂" value={readings ? Math.round(readings.no2) : '—'} unit="µg/m³" color={colors.accentDark} />
        <StatCard icon="thermometer" label="Temperature" value={readings ? readings.temperature : '—'} unit="°C" color={colors.statusModerate} />
      </View>

      <Text style={styles.sectionTitle}>AQI Trend</Text>
      {hasChartData ? (
        <LineChart
          data={{
            labels: chartValues.map((_, i) => (i % 4 === 0 ? `${i}` : '')),
            datasets: [{ data: chartValues }],
          }}
          width={screenWidth - spacing.lg * 2}
          height={200}
          chartConfig={chartConfig}
          bezier
          style={styles.chart}
        />
      ) : (
        <View style={styles.emptyChart}>
          {loading ? <ActivityIndicator color={colors.primary} /> : (
            <Text style={styles.emptyChartText}>Not enough history yet — check current conditions a few more times to build a trend.</Text>
          )}
        </View>
      )}
    </ScrollView>
  );
}

const chartConfig = {
  backgroundGradientFrom: colors.surface,
  backgroundGradientTo: colors.surface,
  decimalPlaces: 0,
  color: (opacity = 1) => `rgba(8, 145, 178, ${opacity})`,
  labelColor: (opacity = 1) => `rgba(71, 85, 105, ${opacity})`,
  propsForDots: { r: '3', strokeWidth: '1', stroke: colors.primary },
};

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.lg, paddingBottom: spacing.xxl },
  title: { ...typography.h1, color: colors.textPrimary, marginBottom: spacing.lg },
  currentCard: {
    flexDirection: 'row', justifyContent: 'space-between', backgroundColor: colors.surface,
    borderRadius: radius.lg, padding: spacing.lg, borderWidth: 1, borderColor: colors.border,
    marginBottom: spacing.lg,
  },
  currentLabel: { ...typography.caption, color: colors.textMuted },
  currentValue: { ...typography.stat, color: colors.textPrimary, marginVertical: 4 },
  predictedBox: { alignItems: 'flex-end' },
  predictedLabel: { ...typography.caption, color: colors.textMuted },
  trendRow: { flexDirection: 'row', alignItems: 'center', gap: 4, marginTop: 4 },
  predictedValue: { ...typography.h2, color: colors.textPrimary },
  trendLabel: { ...typography.caption, color: colors.textSecondary, marginTop: 2 },
  sectionTitle: { ...typography.h3, color: colors.textPrimary, marginBottom: spacing.md },
  statsGrid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  chart: { borderRadius: radius.md, marginBottom: spacing.lg },
  emptyChart: {
    height: 140, alignItems: 'center', justifyContent: 'center',
    backgroundColor: colors.surface, borderRadius: radius.md, padding: spacing.lg,
    borderWidth: 1, borderColor: colors.border, borderStyle: 'dashed',
  },
  emptyChartText: { ...typography.caption, color: colors.textMuted, textAlign: 'center' },
});
