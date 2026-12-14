/**
 * components/StatCard.js
 * Small stat tile used across dashboard/AQI/fog screens.
 */

import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, spacing, radius, typography } from '../theme/colors';

export default function StatCard({ icon, label, value, unit, color }) {
  return (
    <View style={styles.card}>
      <View style={[styles.iconWrap, { backgroundColor: (color || colors.primary) + '1A' }]}>
        <Ionicons name={icon} size={18} color={color || colors.primary} />
      </View>
      <Text style={styles.value}>
        {value}
        {unit ? <Text style={styles.unit}> {unit}</Text> : null}
      </Text>
      <Text style={styles.label}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flexBasis: '48%',
    backgroundColor: colors.surface,
    borderRadius: radius.md,
    padding: spacing.md,
    marginBottom: spacing.md,
    borderWidth: 1,
    borderColor: colors.border,
  },
  iconWrap: {
    width: 32, height: 32, borderRadius: radius.round,
    alignItems: 'center', justifyContent: 'center', marginBottom: spacing.sm,
  },
  value: { ...typography.h2, color: colors.textPrimary },
  unit: { ...typography.caption, color: colors.textMuted },
  label: { ...typography.caption, color: colors.textSecondary, marginTop: 2 },
});
