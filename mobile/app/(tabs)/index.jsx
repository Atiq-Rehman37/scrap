import React, { useCallback, useState, useEffect, useRef } from "react";

import {
  View,
  Text,
  ScrollView,
  Image,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Alert,
  Animated,
} from "react-native";

import { Ionicons } from "@expo/vector-icons";
import { useRouter, useFocusEffect } from "expo-router";

import colors from "../../constants/colors";
import api from "../../services/api";

import {
  getFavorites,
  addFavorite,
  removeFavorite,
} from "../../services/favoritesService";

import { useCompare } from "../../context/CompareContext";

const categories = [
  { id: 1, name: "Electronics", icon: "laptop-outline" },
  { id: 2, name: "Clothing", icon: "shirt-outline" },
];

const stores = [
  "AliExpress",
  "Amazon",
  "Banggood",
  "Daraz",
  "Flipkart",
  "Joom",
  "Laam",
  "Nordstrom",
  "PriceOye",
  "Zappos",
];

export default function HomeScreen() {
  const router = useRouter();

  const { compareProducts, addToCompare } = useCompare();

  const [products, setProducts] = useState([]);
  const [favoriteIds, setFavoriteIds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [favoriteLoading, setFavoriteLoading] = useState([]);

  // Stores animation
  const storeTranslateX = useRef(new Animated.Value(0)).current;
  const [storeTrackWidth, setStoreTrackWidth] = useState(0);

  useEffect(() => {
    if (!storeTrackWidth) return;

    const animation = Animated.loop(
      Animated.timing(storeTranslateX, {
        toValue: -storeTrackWidth,
        duration: Math.max(storeTrackWidth * 30, 12000),
        useNativeDriver: true,
      }),
    );

    animation.start();

    return () => {
      animation.stop();
      storeTranslateX.setValue(0);
    };
  }, [storeTrackWidth, storeTranslateX]);

  // Load products
  const loadHomeData = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/products");
      setProducts((response.data.products || []).slice(0, 2));
    } catch (err) {
      setProducts([]);
      setError(
        err.response?.data?.detail ||
          "Unable to load products. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  // Load favorites
  const loadFavorites = useCallback(async () => {
    try {
      const response = await getFavorites();

      const ids = (
        Array.isArray(response) ? response : response.favorites || []
      ).map((item) => Number(item.id));

      setFavoriteIds(ids);
    } catch (err) {
      // Favorites require login. Keep Home available for guests.
      setFavoriteIds([]);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      loadHomeData();
      loadFavorites();
    }, [loadHomeData, loadFavorites]),
  );

  const formatPrice = (price) => {
    const amount = Number(price);

    if (!Number.isFinite(amount)) {
      return "Price unavailable";
    }

    return `PKR ${amount.toLocaleString("en-PK")}`;
  };

  const handleSearch = () => {
    router.push("/(tabs)/search");
  };

  // Favorite functionality
  const handleFavorite = async (product) => {
    const productId = Number(product.id);

    if (!productId) {
      Alert.alert("Unavailable", "This product cannot be saved right now.");
      return;
    }

    if (favoriteLoading.includes(productId)) return;

    const isFavorite = favoriteIds.includes(productId);

    setFavoriteLoading((previous) => [...previous, productId]);

    try {
      if (isFavorite) {
        await removeFavorite(productId);

        setFavoriteIds((previous) => previous.filter((id) => id !== productId));
      } else {
        await addFavorite(productId);

        setFavoriteIds((previous) =>
          previous.includes(productId) ? previous : [...previous, productId],
        );
      }
    } catch (err) {
      Alert.alert(
        "Unable to update Favorites",
        err.response?.data?.detail || "Please login and try again.",
      );
    } finally {
      setFavoriteLoading((previous) =>
        previous.filter((id) => id !== productId),
      );
    }
  };

  // Compare functionality
  const handleAddToCompare = (product) => {
    const alreadyAdded = compareProducts.some(
      (item) => item.product_url === product.product_url,
    );

    if (alreadyAdded) {
      Alert.alert("Already Added", "This product is already in Compare.");
      return;
    }

    if (compareProducts.length >= 4) {
      Alert.alert("Limit Reached", "You can compare a maximum of 4 products.");
      return;
    }

    addToCompare(product);
    Alert.alert("Added", "Product added to Compare.");
  };

  const handleCategory = (category) => {
    router.push({
      pathname: "/(tabs)/search",
      params: { category: category.name },
    });
  };

  return (
    <ScrollView
      style={styles.container}
      showsVerticalScrollIndicator={false}
      contentContainerStyle={styles.scrollContent}
    >
      {/* Header */}
      <View style={styles.header}>
        <View>
          <Text style={styles.logo}>
            Price<Text style={styles.logoHighlight}>Wise</Text>
          </Text>

          <Text style={styles.tagline}>Compare smarter. Save more.</Text>
        </View>

        <TouchableOpacity
          style={styles.notificationButton}
          onPress={() =>
            Alert.alert("Notifications", "You have no new notifications.")
          }
        >
          <Ionicons
            name="notifications-outline"
            size={22}
            color={colors.text}
          />
        </TouchableOpacity>
      </View>

      {/* Search */}
      <TouchableOpacity
        style={styles.searchContainer}
        activeOpacity={0.8}
        onPress={handleSearch}
      >
        <Ionicons name="search-outline" size={21} color="#899795" />

        <Text style={styles.searchPlaceholder}>Search products, brands...</Text>

        <Ionicons
          name="arrow-forward-circle"
          size={23}
          color={colors.primary}
        />
      </TouchableOpacity>

      {/* Categories */}
      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>Explore Categories</Text>

          <TouchableOpacity onPress={handleSearch}>
            <Text style={styles.seeAll}>View all</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.categoryContainer}>
          {categories.map((category) => (
            <TouchableOpacity
              key={category.id}
              style={styles.categoryCard}
              onPress={() => handleCategory(category)}
              activeOpacity={0.8}
            >
              <View style={styles.categoryIcon}>
                <Ionicons
                  name={category.icon}
                  size={25}
                  color={colors.primary}
                />
              </View>

              <View style={styles.categoryTextContainer}>
                <Text style={styles.categoryName}>{category.name}</Text>

                <Text style={styles.categoryCaption}>Explore products</Text>
              </View>

              <Ionicons
                name="chevron-forward"
                size={17}
                color={colors.secondaryText}
              />
            </TouchableOpacity>
          ))}
        </View>
      </View>

      {/* Featured Banner */}
      <View style={styles.banner}>
        <View style={styles.bannerContent}>
          <View style={styles.bannerBadge}>
            <Ionicons name="flash" size={12} color="#D9F8F4" />

            <Text style={styles.bannerLabel}>SMART SHOPPING</Text>
          </View>

          <Text style={styles.bannerTitle}>Shop smart.{"\n"}Save more.</Text>

          <Text style={styles.bannerDescription}>
            Compare prices and discover better deals.
          </Text>

          <TouchableOpacity
            style={styles.bannerButton}
            onPress={handleSearch}
            activeOpacity={0.85}
          >
            <Text style={styles.bannerButtonText}>Explore Now</Text>

            <Ionicons name="arrow-forward" size={15} color="#FFFFFF" />
          </TouchableOpacity>
        </View>

        <View style={styles.bannerIconCircle}>
          <Ionicons name="pricetags" size={49} color="#FFFFFF" />
        </View>
      </View>

      {/* Our Stores - Below Green Banner */}
      <View style={styles.storesSection}>
        <View style={styles.storesHeader}>
          <Text style={styles.storesTitle}>Our Stores</Text>

          <Text style={styles.storesSubtitle}>Explore shopping platforms</Text>
        </View>

        <View style={styles.storeMarquee}>
          <Animated.View
            style={[
              styles.storeTrack,
              {
                transform: [{ translateX: storeTranslateX }],
              },
            ]}
          >
            {[0, 1].map((copy) => (
              <View
                key={copy}
                style={styles.storeGroup}
                onLayout={
                  copy === 0
                    ? (event) =>
                        setStoreTrackWidth(event.nativeEvent.layout.width)
                    : undefined
                }
              >
                {stores.map((store) => (
                  <View key={`${copy}-${store}`} style={styles.storePill}>
                    <Text style={styles.storeText}>{store}</Text>
                  </View>
                ))}
              </View>
            ))}
          </Animated.View>
        </View>
      </View>

      {/* Popular Products */}
      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <View>
            <Text style={styles.sectionTitle}>Popular Products</Text>

            <Text style={styles.sectionSubtitle}>
              Products from our database
            </Text>
          </View>

          <TouchableOpacity onPress={handleSearch}>
            <Text style={styles.seeAll}>See all</Text>
          </TouchableOpacity>
        </View>

        {loading && (
          <View style={styles.stateContainer}>
            <ActivityIndicator size="large" color={colors.primary} />

            <Text style={styles.stateText}>Loading products...</Text>
          </View>
        )}

        {!loading && error !== "" && (
          <View style={styles.stateContainer}>
            <Ionicons
              name="cloud-offline-outline"
              size={35}
              color={colors.secondaryText}
            />

            <Text style={styles.stateTitle}>Couldn't load products</Text>

            <Text style={styles.stateText}>{error}</Text>

            <TouchableOpacity style={styles.retryButton} onPress={loadHomeData}>
              <Text style={styles.retryText}>Try Again</Text>
            </TouchableOpacity>
          </View>
        )}

        {!loading && !error && products.length === 0 && (
          <View style={styles.stateContainer}>
            <Ionicons
              name="cube-outline"
              size={38}
              color={colors.secondaryText}
            />

            <Text style={styles.stateTitle}>No products available</Text>

            <Text style={styles.stateText}>
              Products will appear here when available.
            </Text>
          </View>
        )}

        {!loading && !error && products.length > 0 && (
          <View style={styles.productContainer}>
            {products.map((product, index) => {
              const isFavorite = favoriteIds.includes(Number(product.id));

              const isFavoriteLoading = favoriteLoading.includes(
                Number(product.id),
              );

              return (
                <View
                  key={product.id || product.product_url || index}
                  style={styles.productCard}
                >
                  <View style={styles.productImageContainer}>
                    <Image
                      source={{
                        uri:
                          product.image_url ||
                          "https://placehold.co/400x400?text=No+Image",
                      }}
                      style={styles.productImage}
                      resizeMode="contain"
                    />

                    <TouchableOpacity
                      style={styles.favoriteButton}
                      onPress={() => handleFavorite(product)}
                      disabled={isFavoriteLoading}
                      activeOpacity={0.7}
                    >
                      {isFavoriteLoading ? (
                        <ActivityIndicator
                          size="small"
                          color={colors.primary}
                        />
                      ) : (
                        <Ionicons
                          name={isFavorite ? "heart" : "heart-outline"}
                          size={20}
                          color={isFavorite ? "#E5485D" : colors.primary}
                        />
                      )}
                    </TouchableOpacity>
                  </View>

                  <View style={styles.productInfo}>
                    <Text style={styles.productName} numberOfLines={2}>
                      {product.title || "Unnamed Product"}
                    </Text>

                    <Text style={styles.storeName} numberOfLines={1}>
                      {product.store || "Unknown Store"}
                    </Text>

                    <View style={styles.ratingRow}>
                      <Ionicons name="star" size={13} color="#F5B82E" />

                      <Text style={styles.rating}>
                        {product.rating ?? "N/A"}
                      </Text>

                      <Text style={styles.reviews}>
                        ({product.reviews_count ?? 0})
                      </Text>
                    </View>

                    <Text style={styles.productPrice}>
                      {formatPrice(product.price)}
                    </Text>

                    <TouchableOpacity
                      style={styles.compareButton}
                      onPress={() => handleAddToCompare(product)}
                      activeOpacity={0.8}
                    >
                      <Ionicons
                        name="git-compare-outline"
                        size={15}
                        color="#FFFFFF"
                      />

                      <Text style={styles.compareButtonText}>Compare</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              );
            })}
          </View>
        )}
      </View>

      <View style={styles.bottomSpace} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
  },

  scrollContent: {
    paddingBottom: 20,
  },

  // Header
  header: {
    paddingHorizontal: 20,
    paddingTop: 55,
    paddingBottom: 18,
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },

  logo: {
    fontSize: 28,
    fontWeight: "800",
    color: colors.text,
    letterSpacing: -0.8,
  },

  logoHighlight: {
    color: colors.primary,
  },

  tagline: {
    fontSize: 12,
    color: colors.secondaryText,
    marginTop: 3,
  },

  notificationButton: {
    width: 44,
    height: 44,
    backgroundColor: colors.white,
    borderRadius: 15,
    justifyContent: "center",
    alignItems: "center",
    borderWidth: 1,
    borderColor: colors.border,
  },

  // Search
  searchContainer: {
    marginHorizontal: 20,
    backgroundColor: colors.white,
    borderRadius: 15,
    paddingHorizontal: 15,
    height: 54,
    flexDirection: "row",
    alignItems: "center",
    gap: 11,
    borderWidth: 1,
    borderColor: colors.border,
  },

  searchPlaceholder: {
    flex: 1,
    fontSize: 13,
    color: "#899795",
  },

  // Sections
  section: {
    marginTop: 27,
    paddingHorizontal: 20,
  },

  sectionHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 14,
  },

  sectionTitle: {
    fontSize: 17,
    fontWeight: "800",
    color: colors.text,
  },

  sectionSubtitle: {
    fontSize: 11,
    color: colors.secondaryText,
    marginTop: 4,
  },

  seeAll: {
    color: colors.primary,
    fontSize: 12,
    fontWeight: "700",
  },

  // Categories
  categoryContainer: {
    flexDirection: "row",
    gap: 11,
  },

  categoryCard: {
    flex: 1,
    backgroundColor: colors.white,
    borderRadius: 15,
    padding: 12,
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    borderWidth: 1,
    borderColor: colors.border,
  },

  categoryIcon: {
    width: 39,
    height: 39,
    borderRadius: 12,
    backgroundColor: "#E8F6F4",
    justifyContent: "center",
    alignItems: "center",
  },

  categoryTextContainer: {
    flex: 1,
  },

  categoryName: {
    fontSize: 11,
    fontWeight: "700",
    color: colors.text,
  },

  categoryCaption: {
    fontSize: 9,
    color: colors.secondaryText,
    marginTop: 3,
  },

  // Featured Banner
  banner: {
    marginHorizontal: 20,
    marginTop: 27,
    backgroundColor: colors.primary,
    borderRadius: 20,
    padding: 19,
    minHeight: 190,
    flexDirection: "row",
    justifyContent: "space-between",
    overflow: "hidden",
  },

  bannerContent: {
    flex: 1,
    zIndex: 1,
  },

  bannerBadge: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
  },

  bannerLabel: {
    fontSize: 9,
    color: "#D9F8F4",
    fontWeight: "800",
    letterSpacing: 1.2,
  },

  bannerTitle: {
    color: colors.white,
    fontSize: 25,
    fontWeight: "800",
    marginTop: 10,
    lineHeight: 30,
  },

  bannerDescription: {
    color: "#E0F5F3",
    fontSize: 11,
    marginTop: 7,
  },

  bannerButton: {
    flexDirection: "row",
    alignItems: "center",
    alignSelf: "flex-start",
    backgroundColor: colors.primaryDark,
    paddingHorizontal: 13,
    paddingVertical: 9,
    borderRadius: 9,
    gap: 7,
    marginTop: 13,
  },

  bannerButtonText: {
    color: colors.white,
    fontSize: 11,
    fontWeight: "700",
  },

  bannerIconCircle: {
    width: 95,
    height: 95,
    borderRadius: 48,
    backgroundColor: "rgba(255,255,255,0.13)",
    justifyContent: "center",
    alignItems: "center",
    alignSelf: "center",
    marginLeft: 5,
  },

  // Our Stores
  storesSection: {
    marginTop: 24,
  },

  storesHeader: {
    paddingHorizontal: 20,
    marginBottom: 12,
  },

  storesTitle: {
    fontSize: 17,
    fontWeight: "800",
    color: colors.text,
  },

  storesSubtitle: {
    fontSize: 11,
    color: colors.secondaryText,
    marginTop: 4,
  },

  storeMarquee: {
    width: "100%",
    overflow: "hidden",
    paddingVertical: 5,
  },

  storeTrack: {
    flexDirection: "row",
    alignItems: "center",
  },

  storeGroup: {
    flexDirection: "row",
    alignItems: "center",
    paddingRight: 12,
    gap: 10,
  },

  storePill: {
    backgroundColor: colors.white,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 12,
    paddingHorizontal: 15,
    paddingVertical: 10,
    alignItems: "center",
    justifyContent: "center",
  },

  storeText: {
    fontSize: 12,
    fontWeight: "700",
    color: colors.text,
  },

  // Products
  productContainer: {
    flexDirection: "row",
    gap: 12,
  },

  productCard: {
    flex: 1,
    backgroundColor: colors.white,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: colors.border,
    overflow: "hidden",
  },

  productImageContainer: {
    height: 135,
    backgroundColor: "#F8FAFA",
    justifyContent: "center",
    alignItems: "center",
    position: "relative",
  },

  productImage: {
    width: "85%",
    height: "85%",
  },

  favoriteButton: {
    position: "absolute",
    top: 9,
    right: 9,
    backgroundColor: colors.white,
    width: 34,
    height: 34,
    borderRadius: 18,
    justifyContent: "center",
    alignItems: "center",
    borderWidth: 1,
    borderColor: colors.border,
  },

  productInfo: {
    padding: 11,
  },

  productName: {
    fontSize: 12,
    fontWeight: "700",
    color: colors.text,
    lineHeight: 17,
    minHeight: 34,
  },

  storeName: {
    fontSize: 10,
    color: colors.secondaryText,
    marginTop: 5,
  },

  ratingRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    marginTop: 7,
  },

  rating: {
    fontSize: 10,
    fontWeight: "700",
    color: colors.text,
  },

  reviews: {
    fontSize: 9,
    color: colors.secondaryText,
  },

  productPrice: {
    fontSize: 12,
    fontWeight: "800",
    color: colors.primary,
    marginTop: 9,
  },

  compareButton: {
    backgroundColor: colors.primary,
    borderRadius: 9,
    paddingVertical: 9,
    marginTop: 11,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 5,
  },

  compareButtonText: {
    fontSize: 10,
    fontWeight: "700",
    color: colors.white,
  },

  // Loading and error states
  stateContainer: {
    backgroundColor: colors.white,
    borderRadius: 15,
    padding: 25,
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 1,
    borderColor: colors.border,
    gap: 8,
  },

  stateTitle: {
    fontSize: 14,
    fontWeight: "700",
    color: colors.text,
  },

  stateText: {
    fontSize: 11,
    color: colors.secondaryText,
    textAlign: "center",
    lineHeight: 17,
  },

  retryButton: {
    backgroundColor: colors.primary,
    paddingHorizontal: 20,
    paddingVertical: 9,
    borderRadius: 9,
    marginTop: 7,
  },

  retryText: {
    color: colors.white,
    fontSize: 11,
    fontWeight: "700",
  },

  bottomSpace: {
    height: 25,
  },
});
