/**
 * screens/HealthScreen.js
 * Screen 12 (spec section 12): simple environmental advisory combining
 * AQI + fog into overall risk, explicitly NOT medical advice/diagnosis.
 */

import React, { useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, ActivityIndicator } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useApp } from '../context/AppContext';
import { colors, spacing, radius, typography, riskColor } from '../theme/colors';
import RiskBadge from '../components/RiskBadge';

export default function HealthScreen() {
  const { conditions, loadingConditions, initialize } = useApp();

  useEffect(() => {
    if (!conditions) initialize();
  }, []);

  const aqi = conditions?.aqi;
  const fog = conditions?.fog;
  const risk = conditions?.airwise_risk;

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>Environmental Advisory</Text>

      {loadingConditions && !risk ? (
        <ActivityIndicator color={colors.primary} style={{ marginTop: spacing.xxl }} />
      ) : (
        <>
          <View style={styles.summaryCard}>
            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>AQI</Text>
              {aqi && <RiskBadge label={aqi.category} size="sm" />}
            </View>
            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Fog</Text>
              {fog && <RiskBadge label={fog.category} size="sm" />}
            </View>
            <View style={[styles.summaryRow, { borderTopWidth: 1, borderTopColor: colors.divider, paddingTop: spacing.md, marginTop: spacing.xs }]}>
              <Text style={styles.overallLabel}>Overall Risk</Text>
              {risk && <RiskBadge label={risk.risk_category} />}
            </View>
          </View>

          <View style={styles.recommendationBox}>
            <Ionicons name="bulb-outline" size={20} color={colors.primary} />
            <View style={{ flex: 1 }}>
              <Text style={styles.recommendationTitle}>Recommendation</Text>
              <Text style={styles.recommendationText}>
                "{risk ? risk.advisory : 'Consider a route with lower pollution and fog exposure.'}"
              </Text>
            </View>
          </View>

          <View style={styles.disclaimerBox}>
            <Ionicons name="shield-checkmark-outline" size={18} color={colors.textMuted} />
            <Text style={styles.disclaimerText}>
              {risk?.disclaimer ||
                'This is an AIRWISE environmental/travel indicator developed for this project. It is not a medical diagnosis and should not be used as medical advice.'}
            </Text>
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
  summaryCard: {
    backgroundColor: colors.surface, borderRadius: radius.lg, padding: spacing.lg,
    borderWidth: 1, borderColor: colors.border, marginBottom: spacing.lg, gap: spacing.sm,
  },
  summaryRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  summaryLabel: { ...typography.bodyBold, color: colors.textSecondary },
  overallLabel: { ...typography.h3, color: colors.textPrimary },
  recommendationBox: {
    flexDirection: 'row', gap: spacing.md, backgroundColor: colors.surfaceAlt,
    borderRadius: radius.md, padding: spacing.lg, marginBottom: spacing.lg,
    borderLeftWidth: 4, borderLeftColor: colors.primary,
  },
  recommendationTitle: { ...typography.bodyBold, color: colors.textPrimary, marginBottom: 4 },
  recommendationText: { ...typography.body, color: colors.textSecondary, fontStyle: 'italic', lineHeight: 20 },
  disclaimerBox: {
    flexDirection: 'row', gap: spacing.sm, backgroundColor: colors.divider,
    borderRadius: radius.md, padding: spacing.md,
  },
  disclaimerText: { ...typography.caption, color: colors.textMuted, flex: 1, lineHeight: 16 },
});
