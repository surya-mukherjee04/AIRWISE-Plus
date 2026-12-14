/**
 * screens/MapScreen.js
 * Screen 8 (spec section 8): interactive map showing current GPS
 * location, destination, route alternatives, and environmental overlays.
 * Destination input navigates to SmartRoute for full scoring, and also
 * draws the recommended route polyline directly on this map.
 */

import React, { useState, useEffect, useRef } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import MapView, { Marker, Polyline, PROVIDER_GOOGLE } from 'react-native-maps';
import { Ionicons } from '@expo/vector-icons';
import { useApp } from '../context/AppContext';
import { geocodeAddress } from '../services/location';
import AirwiseAPI from '../services/api';
import { colors, spacing, radius, typography, riskColor } from '../theme/colors';

export default function MapScreen() {
  const { location, initialize } = useApp();
  const mapRef = useRef(null);
  const [destinationText, setDestinationText] = useState('');
  const [destination, setDestination] = useState(null);
  const [routeResult, setRouteResult] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!location) initialize();
  }, []);

  const region = location
    ? {
        latitude: location.latitude,
        longitude: location.longitude,
        latitudeDelta: 0.08,
        longitudeDelta: 0.08,
      }
    : {
        latitude: 22.5726,
        longitude: 88.3639,
        latitudeDelta: 0.08,
        longitudeDelta: 0.08,
      };

  const handleFindRoute = async () => {
    if (!destinationText.trim()) {
      Alert.alert('Enter a destination', 'Please type a destination to search for a route.');
      return;
    }
    setLoading(true);
    try {
      const dest = await geocodeAddress(destinationText);
      if (!dest) {
        Alert.alert('Not found', 'Could not find that destination. Try a more specific address.');
        setLoading(false);
        return;
      }
      setDestination(dest);
      const origin = location || { latitude: 22.5726, longitude: 88.3639 };
      const result = await AirwiseAPI.scoreRoutes({
        origin_lat: origin.latitude,
        origin_lon: origin.longitude,
        dest_lat: dest.latitude,
        dest_lon: dest.longitude,
        origin_label: 'Current Location',
        dest_label: destinationText,
      });
      setRouteResult(result);

      if (mapRef.current) {
        mapRef.current.fitToCoordinates(
          [origin, dest],
          { edgePadding: { top: 80, right: 80, bottom: 80, left: 80 }, animated: true }
        );
      }
    } catch (e) {
      Alert.alert('Error', e.message);
    } finally {
      setLoading(false);
    }
  };

  const recommendedRoute = routeResult?.routes?.find((r) => r.is_recommended);

  return (
    <View style={styles.container}>
      <View style={styles.searchBar}>
        <Ionicons name="search" size={18} color={colors.textMuted} />
        <TextInput
          style={styles.input}
          placeholder="Enter destination"
          placeholderTextColor={colors.textMuted}
          value={destinationText}
          onChangeText={setDestinationText}
          onSubmitEditing={handleFindRoute}
          returnKeyType="search"
        />
        <TouchableOpacity onPress={handleFindRoute} disabled={loading}>
          {loading ? <ActivityIndicator color={colors.primary} /> : (
            <Ionicons name="arrow-forward-circle" size={26} color={colors.primary} />
          )}
        </TouchableOpacity>
      </View>

      <MapView
        ref={mapRef}
        style={styles.map}
        provider={PROVIDER_GOOGLE}
        initialRegion={region}
        region={location ? region : undefined}
        showsUserLocation
        showsMyLocationButton
      >
        {location && (
          <Marker coordinate={location} title="You are here" pinColor={colors.primary} />
        )}
        {destination && (
          <Marker coordinate={destination} title={destinationText} pinColor={colors.statusHigh} />
        )}
        {routeResult?.routes?.map((r) => (
          <Polyline
            key={r.route_label}
            coordinates={r.geometry.map(([lat, lon]) => ({ latitude: lat, longitude: lon }))}
            strokeColor={r.is_recommended ? colors.statusGood : colors.textMuted}
            strokeWidth={r.is_recommended ? 5 : 3}
            lineDashPattern={r.is_recommended ? undefined : [8, 6]}
          />
        ))}
      </MapView>

      {recommendedRoute && (
        <View style={styles.resultCard}>
          <View style={styles.resultHeader}>
            <Ionicons name="checkmark-circle" size={18} color={colors.statusGood} />
            <Text style={styles.resultTitle}>Route {recommendedRoute.route_label} recommended</Text>
          </View>
          <Text style={styles.resultSub}>
            {recommendedRoute.distance_km} km · {recommendedRoute.duration_min} min ·{' '}
            AQI: <Text style={{ color: riskColor(recommendedRoute.aqi_exposure_level) }}>{recommendedRoute.aqi_exposure_level}</Text> ·{' '}
            Fog: <Text style={{ color: riskColor(recommendedRoute.fog_risk_level) }}>{recommendedRoute.fog_risk_level}</Text>
          </Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  searchBar: {
    flexDirection: 'row', alignItems: 'center', gap: spacing.sm,
    backgroundColor: colors.surface, margin: spacing.md, padding: spacing.sm,
    borderRadius: radius.md, borderWidth: 1, borderColor: colors.border,
    position: 'absolute', top: 8, left: 0, right: 0, zIndex: 10, elevation: 4,
  },
  input: { flex: 1, ...typography.body, color: colors.textPrimary, paddingVertical: 4 },
  map: { flex: 1 },
  resultCard: {
    position: 'absolute', bottom: spacing.lg, left: spacing.md, right: spacing.md,
    backgroundColor: colors.surface, borderRadius: radius.md, padding: spacing.md,
    borderWidth: 1, borderColor: colors.statusGood, elevation: 4,
  },
  resultHeader: { flexDirection: 'row', alignItems: 'center', gap: spacing.xs },
  resultTitle: { ...typography.bodyBold, color: colors.textPrimary },
  resultSub: { ...typography.caption, color: colors.textSecondary, marginTop: 4 },
});
