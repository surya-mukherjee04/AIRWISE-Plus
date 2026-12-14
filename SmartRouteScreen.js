/**
 * screens/SmartRouteScreen.js
 * Screen 9 (spec section 9): route comparison cards for a chosen
 * origin/destination, with a clear recommendation and plain-language
 * explanation, backed by POST /api/routes/score.
 */

import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ScrollView, ActivityIndicator, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useApp } from '../context/AppContext';
import { geocodeAddress } from '../services/location';
import AirwiseAPI from '../services/api';
import { colors, spacing, radius, typography } from '../theme/colors';
import RouteCard from '../components/RouteCard';

export default function SmartRouteScreen() {
  const { location } = useApp();
  const [destinationText, setDestinationText] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!destinationText.trim()) {
      Alert.alert('Enter a destination', 'Type where you want to go.');
      return;
    }
    setLoading(true);
    setResult(null);
    try {
      const dest = await geocodeAddress(destinationText);
      if (!dest) {
        Alert.alert('Not found', 'Could not find that destination. Try a more specific address.');
        return;
      }
      const origin = location || { latitude: 22.5726, longitude: 88.3639 };
      const data = await AirwiseAPI.scoreRoutes({
        origin_lat: origin.latitude,
        origin_lon: origin.longitude,
        dest_lat: dest.latitude,
        dest_lon: dest.longitude,
        origin_label: 'Current Location',
        dest_label: destinationText,
      });
      setResult(data);
    } catch (e) {
      Alert.alert('Error', e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>Smart Route</Text>
      <Text style={styles.subtitle}>Find the cleanest, safest, most energy-efficient route — not just the shortest.</Text>

      <View style={styles.searchRow}>
        <TextInput
          style={styles.input}
          placeholder="Destination"
          placeholderTextColor={colors.textMuted}
          value={destinationText}
          onChangeText={setDestinationText}
          onSubmitEditing={handleSearch}
        />
        <TouchableOpacity style={styles.searchButton} onPress={handleSearch} disabled={loading}>
          {loading ? <ActivityIndicator color={colors.textOnPrimary} /> : (
            <Text style={styles.searchButtonText}>Search</Text>
          )}
        </TouchableOpacity>
      </View>

      {result && (
        <>
          <View style={styles.metaRow}>
            <Ionicons name="git-network" size={14} color={colors.textMuted} />
            <Text style={styles.metaText}>
              {result.routes.length} routes compared · source: {result.routing_source}
            </Text>
          </View>
          {result.routes
            .slice()
            .sort((a, b) => a.total_route_score - b.total_route_score)
            .map((r) => (
              <RouteCard key={r.route_label} route={r} />
            ))}

          <View style={styles.noteBox}>
            <Ionicons name="information-circle-outline" size={16} color={colors.textMuted} />
            <Text style={styles.noteText}>{result.note}</Text>
          </View>
        </>
      )}

      {!result && !loading && (
        <View style={styles.emptyState}>
          <Ionicons name="navigate-circle-outline" size={48} color={colors.textMuted} />
          <Text style={styles.emptyText}>Enter a destination above to compare routes.</Text>
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { padding: spacing.lg, paddingBottom: spacing.xxl },
  title: { ...typography.h1, color: colors.textPrimary },
  subtitle: { ...typography.body, color: colors.textSecondary, marginTop: 4, marginBottom: spacing.lg },
  searchRow: { flexDirection: 'row', gap: spacing.sm, marginBottom: spacing.lg },
  input: {
    flex: 1, backgroundColor: colors.surface, borderRadius: radius.md,
    borderWidth: 1, borderColor: colors.border, paddingHorizontal: spacing.md,
    ...typography.body, color: colors.textPrimary,
  },
  searchButton: {
    backgroundColor: colors.primary, borderRadius: radius.md,
    paddingHorizontal: spacing.lg, alignItems: 'center', justifyContent: 'center',
  },
  searchButtonText: { ...typography.bodyBold, color: colors.textOnPrimary },
  metaRow: { flexDirection: 'row', alignItems: 'center', gap: spacing.xs, marginBottom: spacing.md },
  metaText: { ...typography.caption, color: colors.textMuted },
  noteBox: {
    flexDirection: 'row', gap: spacing.sm, backgroundColor: colors.surfaceAlt,
    borderRadius: radius.md, padding: spacing.md, marginTop: spacing.sm,
  },
  noteText: { ...typography.caption, color: colors.textSecondary, flex: 1, lineHeight: 17 },
  emptyState: { alignItems: 'center', paddingVertical: spacing.xxl * 2, gap: spacing.md },
  emptyText: { ...typography.body, color: colors.textMuted, textAlign: 'center' },
});
