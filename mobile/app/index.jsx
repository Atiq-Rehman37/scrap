import React, { useEffect, useRef } from "react";
import {
  View,
  Text,
  StyleSheet,
  ActivityIndicator,
  Animated,
} from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { useRouter } from "expo-router";

export default function SplashScreen() {
  const router = useRouter();

  const fadeAnim = useRef(new Animated.Value(0)).current;
  const scaleAnim = useRef(new Animated.Value(0.8)).current;

  useEffect(() => {
    Animated.parallel([
      Animated.timing(fadeAnim, {
        toValue: 1,
        duration: 1200,
        useNativeDriver: true,
      }),
      Animated.spring(scaleAnim, {
        toValue: 1,
        friction: 5,
        useNativeDriver: true,
      }),
    ]).start();

    const timer = setTimeout(() => {
      router.replace("/(auth)/login");
    }, 5000);

    return () => clearTimeout(timer);
  }, []);

  return (
    <LinearGradient
      colors={["#071B24", "#092E36", "#005F60"]}
      locations={[0, 0.6, 1]}
      style={styles.container}
    >
      <View style={styles.glowTop} />
      <View style={styles.glowBottom} />

      <Animated.View
        style={[
          styles.content,
          {
            opacity: fadeAnim,
            transform: [{ scale: scaleAnim }],
          },
        ]}
      >
        <View style={styles.logoBox}>
          <LinearGradient
            colors={["#12CFC1", "#008F8C", "#006B70"]}
            style={styles.logoGradient}
          >
            <Ionicons name="pricetags" size={48} color="#FFFFFF" />
          </LinearGradient>
        </View>

        <Text style={styles.appName}>
          Price<Text style={styles.highlight}>Wise</Text>
        </Text>

        <Text style={styles.tagline}>Compare Smart. Save More.</Text>

        <View style={styles.divider} />

        <Text style={styles.description}>Your smarter way to shop</Text>
      </Animated.View>

      <View style={styles.bottomSection}>
        <ActivityIndicator size="small" color="#27D9CE" />
        <Text style={styles.loadingText}>Preparing your experience...</Text>
        <Text style={styles.footer}>SMART SHOPPING STARTS HERE</Text>
      </View>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    overflow: "hidden",
  },
  glowTop: {
    position: "absolute",
    width: 280,
    height: 280,
    borderRadius: 140,
    backgroundColor: "#00BFB5",
    opacity: 0.1,
    top: -100,
    right: -100,
  },
  glowBottom: {
    position: "absolute",
    width: 300,
    height: 300,
    borderRadius: 150,
    backgroundColor: "#00D5C8",
    opacity: 0.09,
    bottom: -130,
    left: -100,
  },
  content: {
    alignItems: "center",
    marginTop: -35,
  },
  logoBox: {
    padding: 8,
    borderRadius: 32,
    backgroundColor: "rgba(255,255,255,0.08)",
    marginBottom: 28,
  },
  logoGradient: {
    width: 105,
    height: 105,
    borderRadius: 26,
    justifyContent: "center",
    alignItems: "center",
  },
  appName: {
    color: "#FFFFFF",
    fontSize: 43,
    fontWeight: "800",
    letterSpacing: 1,
  },
  highlight: {
    color: "#25D9CE",
  },
  tagline: {
    color: "#C5E5E3",
    fontSize: 16,
    marginTop: 12,
    letterSpacing: 1,
  },
  divider: {
    width: 55,
    height: 3,
    backgroundColor: "#20CFC4",
    borderRadius: 5,
    marginTop: 25,
    marginBottom: 18,
  },
  description: {
    color: "#A9C8C7",
    fontSize: 14,
    letterSpacing: 0.5,
  },
  bottomSection: {
    position: "absolute",
    bottom: 55,
    alignItems: "center",
  },
  loadingText: {
    color: "#B8D5D3",
    fontSize: 12,
    marginTop: 12,
  },
  footer: {
    color: "#6FA6A3",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 2,
    marginTop: 30,
  },
});
