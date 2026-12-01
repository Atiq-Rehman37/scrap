import React, { useEffect, useState, useCallback } from "react";
import {
  View,
  Text,
  TextInput,
  ScrollView,
  Image,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Alert,
} from "react-native";

import { Ionicons } from "@expo/vector-icons";
import { useFocusEffect } from "expo-router";

import colors from "../../constants/colors";
import api from "../../services/api";
import { useCompare } from "../../context/CompareContext";

import {
  getFavorites,
  addFavorite,
  removeFavorite,
} from "../../services/favoritesService";

export default function SearchScreen() {
  const [search, setSearch] = useState("");
  const [products, setProducts] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [favoriteIds, setFavoriteIds] = useState([]);
  const [favoriteLoading, setFavoriteLoading] = useState([]);

  const { compareProducts, addToCompare } = useCompare();

  // Load favorites whenever Search screen becomes active
  useFocusEffect(
    useCallback(() => {
      let isActive = true;

      const loadFavorites = async () => {
        try {
          const response = await getFavorites();

          if (isActive) {
            const ids = (response.favorites || []).map((product) =>
              Number(product.id),
            );

            setFavoriteIds(ids);
          }
        } catch (err) {
          console.log(
            "Favorites loading error:",
            err.response?.data || err.message,
          );
        }
      };

      loadFavorites();

      return () => {
        isActive = false;
      };
    }, []),
  );

  // Add product to Compare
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

    Alert.alert("Success", "Product added to Compare!");
  };

  // Add or remove product from Favorites
  const handleToggleFavorite = async (product) => {
    const productId = Number(product.id);

    if (!Number.isInteger(productId) || productId <= 0) {
      Alert.alert("Error", "Product database ID is missing. Please try again.");
      return;
    }

    if (favoriteLoading.includes(productId)) {
      return;
    }

    setFavoriteLoading((previous) => [...previous, productId]);

    try {
      if (favoriteIds.includes(productId)) {
        const response = await removeFavorite(productId);

        if (response.status === "success" || response.status === "not_found") {
          setFavoriteIds((previous) =>
            previous.filter((id) => id !== productId),
          );

          Alert.alert("Removed", "Product removed from favorites.");
        }
      } else {
        const response = await addFavorite(productId);

        if (
          response.status === "success" ||
          response.status === "already_exists"
        ) {
          setFavoriteIds((previous) =>
            previous.includes(productId) ? previous : [...previous, productId],
          );

          Alert.alert("Success", "Product saved to favorites.");
        }
      }
    } catch (err) {
      Alert.alert(
        "Error",
        err.response?.data?.detail ||
          err.message ||
          "Unable to update favorites. Please try again.",
      );
    } finally {
      setFavoriteLoading((previous) =>
        previous.filter((id) => id !== productId),
      );
    }
  };

  // Fetch products and AI recommendations
  useEffect(() => {
    let isActive = true;

    const timer = setTimeout(
      async () => {
        try {
          setLoading(true);
          setError("");

          let response;

          if (search.trim()) {
            response = await api.get("/search", {
              params: { q: search.trim() },
            });
          } else {
            response = await api.get("/products");
          }

          if (isActive) {
            const allProducts = response.data.products || [];

            setProducts(allProducts);

            // Get AI recommendations from backend
            const aiRecommendations = response.data.ai?.recommendations || [];

            // Filter weak product matches
            const filteredRecommendations = aiRecommendations.filter(
              (product) => Number(product.query_match_score ?? 0) >= 0.75,
            );

            setRecommendations(search.trim() ? filteredRecommendations : []);
          }
        } catch (err) {
          if (isActive) {
            setProducts([]);
            setRecommendations([]);

            setError(
              err.response?.data?.detail ||
                "Unable to load products. Please try again.",
            );
          }
        } finally {
          if (isActive) {
            setLoading(false);
          }
        }
      },
      search.trim() ? 700 : 0,
    );

    return () => {
      isActive = false;
      clearTimeout(timer);
    };
  }, [search]);

  // Format product price
  const formatPrice = (price) => {
    const amount = Number(price);

    if (!Number.isFinite(amount)) {
      return "Price unavailable";
    }

    return `PKR ${amount.toLocaleString("en-PK")}`;
  };

  // Render product card
  const renderProductCard = (product, index) => {
    const productId = Number(product.id);
    const isFavorite = favoriteIds.includes(productId);
    const isFavoriteLoading = favoriteLoading.includes(productId);

    return (
      <View
        key={product.id || product.product_url || index}
        style={styles.productCard}
      >
        <Image
          source={{
            uri:
              product.image_url || "https://placehold.co/400x400?text=No+Image",
          }}
          style={styles.productImage}
          resizeMode="cover"
        />

        <View style={styles.productDetails}>
          <Text style={styles.productName} numberOfLines={2}>
            {product.title}
          </Text>

          <Text style={styles.store}>{product.store}</Text>

          <View style={styles.ratingRow}>
            <Ionicons name="star" size={14} color="#F5B82E" />

            <Text style={styles.rating}>{product.rating ?? "N/A"}</Text>

            <Text style={styles.reviews}>
              ({product.reviews_count ?? 0} reviews)
            </Text>
          </View>

          <Text style={styles.price}>{formatPrice(product.price)}</Text>

          <TouchableOpacity
            style={styles.compareButton}
            onPress={() => handleAddToCompare(product)}
          >
            <Ionicons name="git-compare-outline" size={15} color="#FFFFFF" />

            <Text style={styles.compareText}>Add to Compare</Text>
          </TouchableOpacity>
        </View>

        <TouchableOpacity
          style={styles.favoriteButton}
          onPress={() => handleToggleFavorite(product)}
          disabled={isFavoriteLoading}
        >
          {isFavoriteLoading ? (
            <ActivityIndicator size="small" color={colors.primary} />
          ) : (
            <Ionicons
              name={isFavorite ? "heart" : "heart-outline"}
              size={20}
              color={isFavorite ? "#E53955" : colors.primary}
            />
          )}
        </TouchableOpacity>
      </View>
    );
  };

  // AI recommendation card
  const renderRecommendationCard = (product, index) => {
    const tier = product.recommendation_tier || "Recommended";

    const confidence = Number(product.prediction_confidence ?? 0);

    const confidencePercentage = `${Math.round(confidence * 100)}%`;

    return (
      <View
        key={product.id || product.product_url || index}
        style={styles.recommendationCard}
      >
        <View style={styles.recommendationTop}>
          <View style={styles.aiLabel}>
            <Ionicons name="sparkles" size={14} color={colors.primary} />

            <Text style={styles.aiLabelText}>AI Recommended</Text>
          </View>

          <View
            style={[
              styles.tierBadge,
              tier === "High"
                ? styles.highTier
                : tier === "Medium"
                  ? styles.mediumTier
                  : styles.lowTier,
            ]}
          >
            <Text style={styles.tierText}>{tier}</Text>
          </View>
        </View>

        {renderProductCard(product, index)}

        <View style={styles.aiDetails}>
          <View style={styles.aiDetailItem}>
            <Text style={styles.aiDetailLabel}>AI Confidence</Text>
            <Text style={styles.aiDetailValue}>{confidencePercentage}</Text>
          </View>

          <View style={styles.aiDetailItem}>
            <Text style={styles.aiDetailLabel}>Review Evidence</Text>
            <Text style={styles.aiDetailValue}>
              {product.reliability?.review_evidence || "Unknown"}
            </Text>
          </View>

          <View style={styles.aiDetailItem}>
            <Text style={styles.aiDetailLabel}>Reliability</Text>
            <Text style={styles.aiDetailValue}>
              {product.reliability?.reliability_status || "Unknown"}
            </Text>
          </View>
        </View>
      </View>
    );
  };

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.title}>Search Products</Text>

        <Text style={styles.subtitle}>
          Find and compare products across stores.
        </Text>
      </View>

      {/* Search Bar */}
      <View style={styles.searchBox}>
        <Ionicons name="search-outline" size={21} color="#899795" />

        <TextInput
          value={search}
          onChangeText={setSearch}
          placeholder="Search products or brands..."
          placeholderTextColor="#899795"
          style={styles.input}
          returnKeyType="search"
        />

        {search.length > 0 && (
          <TouchableOpacity onPress={() => setSearch("")}>
            <Ionicons name="close-circle" size={20} color="#899795" />
          </TouchableOpacity>
        )}

        <Ionicons name="options-outline" size={22} color={colors.primary} />
      </View>

      {/* Results Header - Only one heading */}
      <View style={styles.resultHeader}>
        <Text style={styles.resultTitle}>
          {search.trim() ? "Search Results" : "Popular Products"}
        </Text>

        <Text style={styles.resultCount}>{products.length} products</Text>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        <View style={styles.productList}>
          {/* Loading */}
          {loading && (
            <View style={styles.loading}>
              <ActivityIndicator size="large" color={colors.primary} />

              <Text style={styles.loadingText}>
                {search.trim()
                  ? "Searching across stores..."
                  : "Loading products..."}
              </Text>
            </View>
          )}

          {/* Error */}
          {!loading && error !== "" && (
            <View style={styles.empty}>
              <Ionicons
                name="cloud-offline-outline"
                size={45}
                color="#AAB8B6"
              />

              <Text style={styles.emptyTitle}>Something went wrong</Text>

              <Text style={styles.emptyText}>{error}</Text>

              <TouchableOpacity
                style={styles.retryButton}
                onPress={() => setSearch((value) => value + " ")}
              >
                <Text style={styles.retryText}>Retry</Text>
              </TouchableOpacity>
            </View>
          )}

          {/* AI Recommended Products */}
          {!loading &&
            !error &&
            search.trim() !== "" &&
            recommendations.length > 0 && (
              <View style={styles.section}>
                <View style={styles.sectionHeader}>
                  <View style={styles.sectionTitleRow}>
                    <Ionicons
                      name="sparkles"
                      size={19}
                      color={colors.primary}
                    />

                    <Text style={styles.sectionTitle}>
                      AI Recommended Products
                    </Text>
                  </View>

                  <Text style={styles.sectionCount}>
                    {recommendations.length} recommended
                  </Text>
                </View>

                <Text style={styles.sectionSubtitle}>
                  Products selected using AI ranking and reliability signals.
                </Text>

                {recommendations.map((product, index) =>
                  renderRecommendationCard(product, index),
                )}
              </View>
            )}

          {/* All Search Results */}
          {!loading && !error && products.length > 0 && (
            <View style={styles.section}>
              {search.trim() !== "" && (
                <View style={styles.sectionHeader}>
                  <Text style={styles.sectionTitle}>All Search Results</Text>

                  <Text style={styles.sectionCount}>
                    {products.length} products
                  </Text>
                </View>
              )}

              {products.map((product, index) =>
                renderProductCard(product, index),
              )}
            </View>
          )}

          {/* No Products */}
          {!loading && !error && products.length === 0 && (
            <View style={styles.empty}>
              <Ionicons name="search-outline" size={45} color="#AAB8B6" />

              <Text style={styles.emptyTitle}>No products found</Text>

              <Text style={styles.emptyText}>
                Try searching for another product.
              </Text>
            </View>
          )}
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
    paddingTop: 55,
  },

  header: {
    paddingHorizontal: 20,
    marginBottom: 20,
  },

  title: {
    fontSize: 25,
    fontWeight: "800",
    color: colors.text,
  },

  subtitle: {
    fontSize: 13,
    color: colors.secondaryText,
    marginTop: 6,
  },

  searchBox: {
    height: 52,
    marginHorizontal: 20,
    paddingHorizontal: 14,
    borderRadius: 13,
    backgroundColor: colors.white,
    borderWidth: 1,
    borderColor: colors.border,
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
  },

  input: {
    flex: 1,
    fontSize: 13,
    color: colors.text,
  },

  resultHeader: {
    paddingHorizontal: 20,
    marginTop: 27,
    marginBottom: 15,
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },

  resultTitle: {
    fontSize: 17,
    fontWeight: "700",
    color: colors.text,
  },

  resultCount: {
    fontSize: 12,
    color: colors.secondaryText,
  },

  productList: {
    paddingHorizontal: 20,
    paddingBottom: 25,
    gap: 13,
  },

  section: {
    marginBottom: 15,
    gap: 13,
  },

  sectionHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },

  sectionTitleRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 7,
  },

  sectionTitle: {
    fontSize: 16,
    fontWeight: "800",
    color: colors.text,
  },

  sectionCount: {
    fontSize: 11,
    color: colors.secondaryText,
  },

  sectionSubtitle: {
    fontSize: 11,
    color: colors.secondaryText,
    marginTop: -7,
  },

  recommendationCard: {
    backgroundColor: "#F0F9F8",
    borderRadius: 15,
    padding: 10,
    borderWidth: 1,
    borderColor: "#CDE8E5",
    gap: 10,
  },

  recommendationTop: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingHorizontal: 3,
  },

  aiLabel: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
  },

  aiLabelText: {
    fontSize: 12,
    fontWeight: "800",
    color: colors.primary,
  },

  tierBadge: {
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 20,
  },

  highTier: {
    backgroundColor: "#D9F3E3",
  },

  mediumTier: {
    backgroundColor: "#FFF0C2",
  },

  lowTier: {
    backgroundColor: "#FCE0E0",
  },

  tierText: {
    fontSize: 10,
    fontWeight: "800",
    color: colors.text,
  },

  productCard: {
    flexDirection: "row",
    backgroundColor: colors.white,
    borderRadius: 14,
    padding: 12,
    borderWidth: 1,
    borderColor: colors.border,
    position: "relative",
    gap: 12,
  },

  productImage: {
    width: 105,
    height: 125,
    backgroundColor: "#F9FBFB",
    borderRadius: 10,
  },

  productDetails: {
    flex: 1,
    justifyContent: "center",
    paddingRight: 15,
  },

  productName: {
    fontSize: 13,
    fontWeight: "700",
    color: colors.text,
  },

  store: {
    fontSize: 11,
    color: colors.secondaryText,
    marginTop: 5,
  },

  ratingRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    marginTop: 6,
  },

  rating: {
    fontSize: 11,
    color: colors.text,
    fontWeight: "600",
  },

  reviews: {
    fontSize: 10,
    color: colors.secondaryText,
  },

  price: {
    fontSize: 14,
    fontWeight: "800",
    color: colors.primary,
    marginTop: 7,
  },

  compareButton: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 5,
    backgroundColor: colors.primary,
    paddingVertical: 8,
    borderRadius: 7,
    marginTop: 9,
  },

  compareText: {
    color: colors.white,
    fontSize: 10,
    fontWeight: "700",
  },

  favoriteButton: {
    position: "absolute",
    right: 12,
    top: 12,
    minWidth: 25,
    minHeight: 25,
    alignItems: "center",
    justifyContent: "center",
  },

  aiDetails: {
    flexDirection: "row",
    justifyContent: "space-between",
    paddingHorizontal: 5,
    paddingVertical: 5,
    gap: 5,
  },

  aiDetailItem: {
    flex: 1,
  },

  aiDetailLabel: {
    fontSize: 9,
    color: colors.secondaryText,
    marginBottom: 4,
  },

  aiDetailValue: {
    fontSize: 10,
    fontWeight: "700",
    color: colors.text,
  },

  loading: {
    alignItems: "center",
    paddingVertical: 55,
  },

  loadingText: {
    fontSize: 12,
    color: colors.secondaryText,
    marginTop: 12,
  },

  empty: {
    alignItems: "center",
    paddingVertical: 55,
    paddingHorizontal: 15,
  },

  emptyTitle: {
    fontSize: 16,
    fontWeight: "700",
    color: colors.text,
    marginTop: 12,
  },

  emptyText: {
    fontSize: 12,
    color: colors.secondaryText,
    marginTop: 5,
    textAlign: "center",
  },

  retryButton: {
    backgroundColor: colors.primary,
    paddingHorizontal: 22,
    paddingVertical: 9,
    borderRadius: 7,
    marginTop: 15,
  },

  retryText: {
    color: colors.white,
    fontWeight: "700",
    fontSize: 12,
  },
});
