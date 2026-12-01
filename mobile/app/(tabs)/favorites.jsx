import React, { useState, useCallback } from "react";
import {
  View,
  Text,
  ScrollView,
  Image,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Alert,
} from "react-native";

import { Ionicons } from "@expo/vector-icons";
import { useFocusEffect, router } from "expo-router";

import colors from "../../constants/colors";
import { getFavorites, removeFavorite } from "../../services/favoritesService";
import { useCompare } from "../../context/CompareContext";

export default function FavoritesScreen() {
  const [favorites, setFavorites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [removingIds, setRemovingIds] = useState([]);

  const { compareProducts, addToCompare } = useCompare();

  // Load favorites whenever this screen becomes active
  const loadFavorites = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getFavorites();

      setFavorites(response.favorites || []);
    } catch (err) {
      console.log(
        "Favorites loading error:",
        err.response?.data || err.message,
      );

      setError(
        err.response?.data?.detail ||
          "Unable to load your favorites. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      loadFavorites();
    }, [loadFavorites]),
  );

  // Format product price
  const formatPrice = (price) => {
    const amount = Number(price);

    if (!Number.isFinite(amount)) {
      return "Price unavailable";
    }

    return `PKR ${amount.toLocaleString("en-PK")}`;
  };

  // Remove favorite from database
  const handleRemoveFavorite = async (productId) => {
    if (removingIds.includes(productId)) {
      return;
    }

    setRemovingIds((previous) => [...previous, productId]);

    try {
      const response = await removeFavorite(productId);

      if (response.status === "success" || response.status === "not_found") {
        setFavorites((previous) =>
          previous.filter((product) => product.id !== productId),
        );
      } else {
        Alert.alert("Error", "Unable to remove this favorite.");
      }
    } catch (err) {
      Alert.alert(
        "Error",
        err.response?.data?.detail ||
          "Unable to remove favorite. Please try again.",
      );
    } finally {
      setRemovingIds((previous) => previous.filter((id) => id !== productId));
    }
  };

  // Add favorite product to Compare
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

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.title}>My Favorites</Text>

        <Text style={styles.subtitle}>
          Your saved products, all in one place.
        </Text>
      </View>

      {/* Results Header */}
      <View style={styles.resultHeader}>
        <Text style={styles.sectionTitle}>Saved Products</Text>

        <Text style={styles.resultCount}>{favorites.length} products</Text>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Loading */}
        {loading ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color={colors.primary} />

            <Text style={styles.loadingText}>Loading your favorites...</Text>
          </View>
        ) : error ? (
          /* Error */
          <View style={styles.emptyContainer}>
            <Ionicons name="cloud-offline-outline" size={45} color="#AAB8B6" />

            <Text style={styles.emptyTitle}>Something went wrong</Text>

            <Text style={styles.emptyText}>{error}</Text>

            <TouchableOpacity
              style={styles.retryButton}
              onPress={loadFavorites}
            >
              <Text style={styles.retryText}>Try Again</Text>
            </TouchableOpacity>
          </View>
        ) : favorites.length > 0 ? (
          /* Favorite Products */
          <View style={styles.productList}>
            {favorites.map((product) => (
              <View key={product.id} style={styles.productCard}>
                <Image
                  source={{
                    uri:
                      product.image_url ||
                      "https://placehold.co/400x400?text=No+Image",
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

                  {/* Add to Compare */}
                  <TouchableOpacity
                    style={styles.compareButton}
                    onPress={() => handleAddToCompare(product)}
                  >
                    <Ionicons
                      name="git-compare-outline"
                      size={15}
                      color={colors.white}
                    />

                    <Text style={styles.compareText}>Add to Compare</Text>
                  </TouchableOpacity>
                </View>

                {/* Remove Favorite */}
                <TouchableOpacity
                  style={styles.favoriteButton}
                  onPress={() => handleRemoveFavorite(product.id)}
                  disabled={removingIds.includes(product.id)}
                >
                  {removingIds.includes(product.id) ? (
                    <ActivityIndicator size="small" color="#E34B65" />
                  ) : (
                    <Ionicons name="heart" size={21} color="#E34B65" />
                  )}
                </TouchableOpacity>
              </View>
            ))}
          </View>
        ) : (
          /* Empty Favorites */
          <View style={styles.emptyContainer}>
            <View style={styles.emptyIcon}>
              <Ionicons name="heart-outline" size={42} color={colors.primary} />
            </View>

            <Text style={styles.emptyTitle}>No Favorites Yet</Text>

            <Text style={styles.emptyText}>
              Products you save will appear here.
            </Text>

            <TouchableOpacity
              style={styles.browseButton}
              onPress={() => router.push("/(tabs)/search")}
            >
              <Text style={styles.browseButtonText}>Explore Products</Text>
            </TouchableOpacity>
          </View>
        )}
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
    marginBottom: 25,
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

  resultHeader: {
    paddingHorizontal: 20,
    marginBottom: 15,
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },

  sectionTitle: {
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

  loadingContainer: {
    alignItems: "center",
    paddingVertical: 75,
  },

  loadingText: {
    fontSize: 12,
    color: colors.secondaryText,
    marginTop: 12,
  },

  emptyContainer: {
    alignItems: "center",
    paddingHorizontal: 30,
    paddingVertical: 75,
  },

  emptyIcon: {
    width: 75,
    height: 75,
    borderRadius: 40,
    backgroundColor: "#E5F4F2",
    justifyContent: "center",
    alignItems: "center",
  },

  emptyTitle: {
    fontSize: 17,
    fontWeight: "700",
    color: colors.text,
    marginTop: 16,
  },

  emptyText: {
    fontSize: 13,
    color: colors.secondaryText,
    marginTop: 7,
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

  browseButton: {
    backgroundColor: colors.primary,
    paddingHorizontal: 22,
    paddingVertical: 11,
    borderRadius: 8,
    marginTop: 20,
  },

  browseButtonText: {
    color: colors.white,
    fontSize: 12,
    fontWeight: "700",
  },
});
