import React from "react";
import {
  View,
  Text,
  ScrollView,
  Image,
  TouchableOpacity,
  StyleSheet,
  Linking,
  Alert,
} from "react-native";

import { Ionicons } from "@expo/vector-icons";
import { useRouter } from "expo-router";

import colors from "../../constants/colors";
import { useCompare } from "../../context/CompareContext";

export default function CompareScreen() {
  const router = useRouter();

  const { compareProducts, removeFromCompare, clearCompare } = useCompare();

  // Format product price
  const formatPrice = (price) => {
    const amount = Number(price);

    if (!Number.isFinite(amount)) {
      return "Price unavailable";
    }

    return `PKR ${amount.toLocaleString("en-PK")}`;
  };

  // Find products with valid prices
  const validPriceProducts = compareProducts.filter(
    (product) =>
      product.price !== null &&
      product.price !== undefined &&
      product.price !== "" &&
      Number.isFinite(Number(product.price)) &&
      Number(product.price) >= 0,
  );

  // Find cheapest product
  const cheapestProduct =
    validPriceProducts.length > 0
      ? validPriceProducts.reduce((cheapest, product) =>
          Number(product.price) < Number(cheapest.price) ? product : cheapest,
        )
      : null;

  // Remove one product
  const handleRemove = (product) => {
    removeFromCompare(product.product_url);
  };

  // Clear all products
  const handleClearAll = () => {
    Alert.alert(
      "Clear Comparison",
      "Are you sure you want to remove all selected products?",
      [
        {
          text: "Cancel",
          style: "cancel",
        },
        {
          text: "Clear All",
          style: "destructive",
          onPress: clearCompare,
        },
      ],
    );
  };

  // Open original product page
  const handleViewProduct = async (url) => {
    if (!url) {
      Alert.alert("Unavailable", "Product link is not available.");
      return;
    }

    try {
      const validUrl = new URL(url);

      if (!["http:", "https:"].includes(validUrl.protocol)) {
        throw new Error("Invalid URL");
      }

      await Linking.openURL(validUrl.toString());
    } catch (error) {
      Alert.alert("Unable to Open", "The product link could not be opened.");
    }
  };

  // Navigate to Search
  const handleAddProduct = () => {
    router.push("/(tabs)/search");
  };

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.title}>Compare Products</Text>

        <Text style={styles.subtitle}>
          Compare prices and find the best deal.
        </Text>
      </View>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Selected Products Header */}
        <View style={styles.infoRow}>
          <View>
            <Text style={styles.sectionTitle}>Selected Products</Text>

            <Text style={styles.sectionSubtitle}>
              {compareProducts.length} products added
            </Text>
          </View>

          {compareProducts.length > 0 && (
            <TouchableOpacity
              style={styles.clearButton}
              onPress={handleClearAll}
            >
              <Ionicons name="trash-outline" size={15} color="#DC3545" />

              <Text style={styles.clearText}>Clear All</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* Comparison Cards */}
        {compareProducts.length > 0 && (
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.compareContainer}
          >
            {compareProducts.map((product, index) => {
              const isCheapest =
                cheapestProduct &&
                Number(product.price) === Number(cheapestProduct.price) &&
                product.price !== null &&
                product.price !== undefined &&
                product.price !== "";

              return (
                <View
                  key={product.product_url || index}
                  style={[
                    styles.productCard,
                    isCheapest && styles.cheapestCard,
                  ]}
                >
                  {/* Lowest Price Badge */}
                  {isCheapest && (
                    <View style={styles.lowestBadge}>
                      <Ionicons name="trophy" size={12} color="#FFFFFF" />
                      <Text style={styles.lowestBadgeText}>Lowest Price</Text>
                    </View>
                  )}

                  {/* Remove Button */}
                  <TouchableOpacity
                    style={styles.removeButton}
                    onPress={() => handleRemove(product)}
                  >
                    <Ionicons name="close" size={17} color="#DC3545" />
                  </TouchableOpacity>

                  {/* Product Image */}
                  <Image
                    source={{
                      uri:
                        product.image_url ||
                        "https://placehold.co/400x400?text=No+Image",
                    }}
                    style={styles.productImage}
                    resizeMode="cover"
                  />

                  {/* Product Details */}
                  <Text style={styles.productName} numberOfLines={2}>
                    {product.title || "Unnamed Product"}
                  </Text>

                  <Text style={styles.store}>
                    {product.store || "Unknown Store"}
                  </Text>

                  <View style={styles.divider} />

                  {/* Price */}
                  <Text style={styles.detailLabel}>Price</Text>

                  <Text
                    style={[styles.price, isCheapest && styles.cheapestPrice]}
                  >
                    {formatPrice(product.price)}
                  </Text>

                  {/* Rating */}
                  <Text style={styles.detailLabel}>Rating</Text>

                  <View style={styles.ratingRow}>
                    <Ionicons name="star" size={15} color="#F5B82E" />

                    <Text style={styles.rating}>{product.rating ?? "N/A"}</Text>
                  </View>

                  {/* Reviews */}
                  <Text style={styles.detailLabel}>Reviews</Text>

                  <Text style={styles.reviews}>
                    {product.reviews_count ?? 0} reviews
                  </Text>

                  {/* Availability */}
                  <Text style={styles.detailLabel}>Availability</Text>

                  <View style={styles.availabilityRow}>
                    <Ionicons
                      name={
                        product.availability?.toLowerCase().includes("out")
                          ? "close-circle"
                          : "checkmark-circle"
                      }
                      size={14}
                      color={
                        product.availability?.toLowerCase().includes("out")
                          ? "#DC3545"
                          : "#198754"
                      }
                    />

                    <Text style={styles.availability}>
                      {product.availability || "Unknown"}
                    </Text>
                  </View>

                  {/* View Product */}
                  <TouchableOpacity
                    style={styles.buyButton}
                    onPress={() => handleViewProduct(product.product_url)}
                  >
                    <Text style={styles.buyText}>View Product</Text>

                    <Ionicons name="arrow-forward" size={14} color="#FFFFFF" />
                  </TouchableOpacity>
                </View>
              );
            })}

            {/* Add Product Card */}
            {compareProducts.length < 4 && (
              <TouchableOpacity
                style={styles.addCard}
                onPress={handleAddProduct}
              >
                <View style={styles.addIcon}>
                  <Ionicons name="add" size={28} color={colors.primary} />
                </View>

                <Text style={styles.addTitle}>Add Product</Text>

                <Text style={styles.addSubtitle}>
                  Select another product to compare
                </Text>
              </TouchableOpacity>
            )}
          </ScrollView>
        )}

        {/* Empty State */}
        {compareProducts.length === 0 && (
          <View style={styles.emptyState}>
            <View style={styles.emptyIcon}>
              <Ionicons
                name="git-compare-outline"
                size={38}
                color={colors.primary}
              />
            </View>

            <Text style={styles.emptyTitle}>No Products Selected</Text>

            <Text style={styles.emptyText}>
              Search for products and add them here to compare their prices and
              ratings.
            </Text>

            <TouchableOpacity
              style={styles.searchButton}
              onPress={handleAddProduct}
            >
              <Ionicons name="search-outline" size={17} color={colors.white} />

              <Text style={styles.searchButtonText}>Search Products</Text>
            </TouchableOpacity>
          </View>
        )}

        {/* Smart Recommendation */}
        {compareProducts.length > 0 && (
          <View style={styles.recommendation}>
            <View style={styles.recommendationIcon}>
              <Ionicons name="sparkles" size={22} color={colors.primary} />
            </View>

            <View style={styles.recommendationContent}>
              <Text style={styles.recommendationTitle}>
                PriceWise Recommendation
              </Text>

              {cheapestProduct ? (
                <>
                  <Text style={styles.recommendationText}>
                    {cheapestProduct.title} from {cheapestProduct.store} has the
                    lowest listed price at {formatPrice(cheapestProduct.price)}.
                  </Text>

                  <View style={styles.recommendationTip}>
                    <Ionicons
                      name="information-circle-outline"
                      size={15}
                      color={colors.primary}
                    />

                    <Text style={styles.recommendationTipText}>
                      Check its rating, reviews and availability before
                      purchasing. The lowest price does not always mean the best
                      overall value.
                    </Text>
                  </View>
                </>
              ) : (
                <Text style={styles.recommendationText}>
                  Price information is not available for the selected products
                  yet.
                </Text>
              )}
            </View>
          </View>
        )}

        <View style={styles.bottomSpace} />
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

  infoRow: {
    paddingHorizontal: 20,
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 16,
  },

  sectionTitle: {
    fontSize: 17,
    fontWeight: "700",
    color: colors.text,
  },

  sectionSubtitle: {
    fontSize: 12,
    color: colors.secondaryText,
    marginTop: 4,
  },

  clearButton: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
  },

  clearText: {
    color: "#DC3545",
    fontSize: 12,
    fontWeight: "600",
  },

  compareContainer: {
    paddingHorizontal: 20,
    gap: 13,
    paddingBottom: 10,
  },

  productCard: {
    width: 190,
    backgroundColor: colors.white,
    borderRadius: 15,
    padding: 13,
    borderWidth: 1,
    borderColor: colors.border,
  },

  cheapestCard: {
    borderColor: colors.success,
    borderWidth: 1.5,
  },

  lowestBadge: {
    alignSelf: "flex-start",
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    backgroundColor: colors.success,
    borderRadius: 6,
    paddingHorizontal: 7,
    paddingVertical: 5,
    marginBottom: 9,
  },

  lowestBadgeText: {
    fontSize: 10,
    fontWeight: "700",
    color: "#FFFFFF",
  },

  removeButton: {
    position: "absolute",
    right: 10,
    top: 10,
    zIndex: 1,
    backgroundColor: "#FFF1F1",
    borderRadius: 20,
    padding: 4,
  },

  productImage: {
    width: "100%",
    height: 140,
    borderRadius: 10,
    backgroundColor: "#F9FBFB",
  },

  productName: {
    fontSize: 14,
    fontWeight: "700",
    color: colors.text,
    marginTop: 12,
    minHeight: 38,
  },

  store: {
    fontSize: 11,
    color: colors.secondaryText,
    marginTop: 5,
  },

  divider: {
    height: 1,
    backgroundColor: colors.border,
    marginVertical: 12,
  },

  detailLabel: {
    fontSize: 11,
    color: colors.secondaryText,
    marginTop: 8,
  },

  price: {
    fontSize: 15,
    fontWeight: "800",
    color: colors.primary,
    marginTop: 4,
  },

  cheapestPrice: {
    color: colors.success,
  },

  ratingRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
    marginTop: 5,
  },

  rating: {
    fontSize: 13,
    fontWeight: "600",
    color: colors.text,
  },

  reviews: {
    fontSize: 12,
    color: colors.text,
    marginTop: 5,
  },

  availabilityRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
    marginTop: 5,
  },

  availability: {
    fontSize: 11,
    color: colors.text,
    flex: 1,
  },

  buyButton: {
    backgroundColor: colors.primary,
    borderRadius: 8,
    paddingVertical: 10,
    marginTop: 16,
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "center",
    gap: 6,
  },

  buyText: {
    fontSize: 11,
    fontWeight: "700",
    color: colors.white,
  },

  addCard: {
    width: 150,
    minHeight: 370,
    borderWidth: 1.5,
    borderStyle: "dashed",
    borderColor: colors.primary,
    borderRadius: 15,
    justifyContent: "center",
    alignItems: "center",
    padding: 15,
    backgroundColor: "#F0FAF9",
  },

  addIcon: {
    width: 55,
    height: 55,
    borderRadius: 30,
    backgroundColor: "#DDF3F1",
    justifyContent: "center",
    alignItems: "center",
  },

  addTitle: {
    fontSize: 14,
    fontWeight: "700",
    color: colors.primary,
    marginTop: 13,
  },

  addSubtitle: {
    fontSize: 11,
    color: colors.secondaryText,
    textAlign: "center",
    marginTop: 6,
    lineHeight: 17,
  },

  recommendation: {
    marginHorizontal: 20,
    marginTop: 22,
    backgroundColor: "#EAF7F5",
    borderRadius: 13,
    padding: 15,
    flexDirection: "row",
    gap: 12,
    borderWidth: 1,
    borderColor: "#D5ECE9",
  },

  recommendationIcon: {
    width: 38,
    height: 38,
    borderRadius: 10,
    backgroundColor: colors.white,
    justifyContent: "center",
    alignItems: "center",
  },

  recommendationContent: {
    flex: 1,
  },

  recommendationTitle: {
    fontSize: 14,
    fontWeight: "700",
    color: colors.text,
  },

  recommendationText: {
    fontSize: 12,
    color: colors.secondaryText,
    lineHeight: 18,
    marginTop: 5,
  },

  recommendationTip: {
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 5,
    marginTop: 10,
  },

  recommendationTipText: {
    flex: 1,
    fontSize: 11,
    color: colors.text,
    lineHeight: 17,
  },

  emptyState: {
    alignItems: "center",
    paddingHorizontal: 30,
    paddingVertical: 35,
  },

  emptyIcon: {
    width: 75,
    height: 75,
    borderRadius: 40,
    backgroundColor: "#DDF3F1",
    justifyContent: "center",
    alignItems: "center",
  },

  emptyTitle: {
    fontSize: 17,
    fontWeight: "700",
    color: colors.text,
    marginTop: 15,
  },

  emptyText: {
    fontSize: 12,
    color: colors.secondaryText,
    textAlign: "center",
    lineHeight: 19,
    marginTop: 7,
  },

  searchButton: {
    backgroundColor: colors.primary,
    paddingHorizontal: 20,
    paddingVertical: 11,
    borderRadius: 8,
    flexDirection: "row",
    alignItems: "center",
    gap: 7,
    marginTop: 18,
  },

  searchButtonText: {
    fontSize: 12,
    fontWeight: "700",
    color: colors.white,
  },

  bottomSpace: {
    height: 30,
  },
});
