/**
 * App.js
 * AIRWISE+ root navigation: Splash -> bottom-tab main app.
 * Tabs: Home, Map, Smart Route, Air Quality, Fog, Health, History.
 */

import React from 'react';
import { StatusBar } from 'expo-status-bar';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Ionicons } from '@expo/vector-icons';

import { AppProvider } from './src/context/AppContext';
import { colors } from './src/theme/colors';

import SplashScreen from './src/screens/SplashScreen';
import HomeDashboardScreen from './src/screens/HomeDashboardScreen';
import MapScreen from './src/screens/MapScreen';
import SmartRouteScreen from './src/screens/SmartRouteScreen';
import AirQualityScreen from './src/screens/AirQualityScreen';
import FogScreen from './src/screens/FogScreen';
import HealthScreen from './src/screens/HealthScreen';
import HistoryScreen from './src/screens/HistoryScreen';

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

const TAB_ICONS = {
  Home: 'home',
  Map: 'map',
  SmartRoute: 'navigate',
  AirQuality: 'analytics',
  Fog: 'cloud',
  Health: 'heart',
  History: 'time',
};

const TAB_LABELS = {
  Home: 'Home',
  Map: 'Map',
  SmartRoute: 'Route',
  AirQuality: 'AQI',
  Fog: 'Fog',
  Health: 'Health',
  History: 'History',
};

function MainTabs() {
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        headerShown: false,
        tabBarActiveTintColor: colors.primary,
        tabBarInactiveTintColor: colors.textMuted,
        tabBarLabelStyle: { fontSize: 10, fontWeight: '600' },
        tabBarIcon: ({ color, size }) => (
          <Ionicons name={TAB_ICONS[route.name]} size={size ? size - 4 : 18} color={color} />
        ),
        tabBarStyle: { borderTopColor: colors.border },
      })}
    >
      <Tab.Screen name="Home" component={HomeDashboardScreen} options={{ title: TAB_LABELS.Home }} />
      <Tab.Screen name="Map" component={MapScreen} options={{ title: TAB_LABELS.Map }} />
      <Tab.Screen name="SmartRoute" component={SmartRouteScreen} options={{ title: TAB_LABELS.SmartRoute }} />
      <Tab.Screen name="AirQuality" component={AirQualityScreen} options={{ title: TAB_LABELS.AirQuality }} />
      <Tab.Screen name="Fog" component={FogScreen} options={{ title: TAB_LABELS.Fog }} />
      <Tab.Screen name="Health" component={HealthScreen} options={{ title: TAB_LABELS.Health }} />
      <Tab.Screen name="History" component={HistoryScreen} options={{ title: TAB_LABELS.History }} />
    </Tab.Navigator>
  );
}

export default function App() {
  return (
    <AppProvider>
      <StatusBar style="light" />
      <NavigationContainer>
        <Stack.Navigator screenOptions={{ headerShown: false }}>
          <Stack.Screen name="Splash" component={SplashScreen} />
          <Stack.Screen name="MainTabs" component={MainTabs} />
        </Stack.Navigator>
      </NavigationContainer>
    </AppProvider>
  );
}
