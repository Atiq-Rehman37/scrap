import { createContext, useContext, useEffect, useState } from "react";
import axios from "axios";

const ProductContext = createContext();

export function ProductProvider({ children }) {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("electronics");

  const [products, setProducts] = useState([]);
  const [productsFound, setProductsFound] = useState(0);

  // AI recommendation state
  const [aiRecommendations, setAiRecommendations] = useState([]);
  const [aiProductType, setAiProductType] = useState("");
  const [aiCandidatesFound, setAiCandidatesFound] = useState(0);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // =========================
  // LOAD LATEST PRODUCTS
  // =========================

  const loadProducts = async () => {
    try {
      setLoading(true);
      setError(null);

      // Clear search / AI state
      setQuery("");
      setAiRecommendations([]);
      setAiProductType("");
      setAiCandidatesFound(0);

      const response = await axios.get("http://127.0.0.1:8000/api/products");

      setProducts(response.data.products || []);
      setProductsFound(response.data.products_found || 0);
    } catch (error) {
      setError(error.response?.data?.detail || "Failed to load products");

      setProducts([]);
      setProductsFound(0);

      setAiRecommendations([]);
      setAiProductType("");
      setAiCandidatesFound(0);
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // SEARCH PRODUCTS
  // =========================

  const searchProducts = async (searchQuery, selectedCategory = category) => {
    try {
      setLoading(true);
      setError(null);

      // Save query and selected category
      setQuery(searchQuery);
      setCategory(selectedCategory);

      // Remove recommendations from previous search
      setAiRecommendations([]);
      setAiProductType("");
      setAiCandidatesFound(0);

      const response = await axios.get("http://127.0.0.1:8000/api/search", {
        params: {
          q: searchQuery,
          category: selectedCategory,
        },
      });

      // Normal search data
      setQuery(response.data.query || searchQuery);
      setProducts(response.data.products || []);
      setProductsFound(response.data.products_found || 0);

      // AI recommendation data
      setAiRecommendations(response.data.ai?.recommendations || []);
      setAiProductType(response.data.ai?.product_type || "");
      setAiCandidatesFound(response.data.ai?.candidates_found || 0);
    } catch (error) {
      setError(error.response?.data?.detail || "Failed to fetch products");

      setProducts([]);
      setProductsFound(0);

      setAiRecommendations([]);
      setAiProductType("");
      setAiCandidatesFound(0);
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // INITIAL LOAD
  // =========================

  useEffect(() => {
    loadProducts();
  }, []);

  return (
    <ProductContext.Provider
      value={{
        query,
        category,
        setCategory,

        products,
        productsFound,

        // AI data
        aiRecommendations,
        aiProductType,
        aiCandidatesFound,

        loading,
        error,
        loadProducts,
        searchProducts,
      }}
    >
      {children}
    </ProductContext.Provider>
  );
}

export function useProducts() {
  return useContext(ProductContext);
}
