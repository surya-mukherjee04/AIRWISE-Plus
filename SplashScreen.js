/**
 * screens/SplashScreen.js
 * Screen 1 (spec section 7): shows AIRWISE+ branding, then navigates to
 * the main tab navigator after a short delay.
 */

import React, { useEffect, useRef } from 'react';
import { View, Text, StyleSheet, Animated } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, spacing, typography } from '../theme/colors';

export default function SplashScreen({ navigation }) {
  const fade = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    Animated.timing(fade, { toValue: 1, duration: 600, useNativeDriver: true }).start();
    const timer = setTimeout(() => {
      navigation.replace('MainTabs');
    }, 1800);
    return () => clearTimeout(timer);
  }, []);

  return (
    <View style={styles.container}>
      <Animated.View style={{ opacity: fade, alignItems: 'center' }}>
        <View style={styles.iconCircle}>
          <Ionicons name="leaf" size={44} color={colors.textOnPrimary} />
        </View>
        <Text style={styles.title}>AIRWISE+</Text>
        <Text style={styles.subtitle}>Smart Mobility for Cleaner & Safer Travel</Text>
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.primary,
    alignItems: 'center',
    justifyContent: 'center',
  },
  iconCircle: {
    width: 88, height: 88, borderRadius: 44,
    backgroundColor: 'rgba(255,255,255,0.18)',
    alignItems: 'center', justifyContent: 'center',
    marginBottom: spacing.lg,
  },
  title: { ...typography.h1, color: colors.textOnPrimary, letterSpacing: 1 },
  subtitle: {
    ...typography.body, color: 'rgba(255,255,255,0.9)',
    marginTop: spacing.sm, textAlign: 'center', paddingHorizontal: spacing.xl,
  },
});
