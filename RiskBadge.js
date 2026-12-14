/**
 * components/RiskBadge.js
 * Colored pill badge for LOW/MODERATE/HIGH/VERY HIGH style categories.
 */

import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { riskColor, radius, spacing, typography } from '../theme/colors';

export default function RiskBadge({ label, size = 'md' }) {
  const color = riskColor(label);
  const isSmall = size === 'sm';
  return (
    <View style={[
      styles.badge,
      { backgroundColor: color + '22', borderColor: color },
      isSmall && styles.badgeSm,
    ]}>
      <View style={[styles.dot, { backgroundColor: color }]} />
      <Text style={[styles.text, { color }, isSmall && styles.textSm]}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    flexDirection: 'row', alignItems: 'center',
    paddingHorizontal: spacing.md, paddingVertical: spacing.xs,
    borderRadius: radius.round, borderWidth: 1, alignSelf: 'flex-start',
  },
  badgeSm: { paddingHorizontal: spacing.sm, paddingVertical: 3 },
  dot: { width: 7, height: 7, borderRadius: 4, marginRight: 6 },
  text: { ...typography.bodyBold, fontSize: 13 },
  textSm: { fontSize: 11 },
});
