import { createContext, useContext, useEffect, useState } from "react";
import axios from "axios";
import { useAuth } from "./AuthContext";

const FavoritesContext = createContext();

const API_URL = "http://127.0.0.1:8000/api/favorites";

export function FavoritesProvider({ children }) {
  const { user, isAuthenticated, loading: authLoading } = useAuth();

  const [favorites, setFavorites] = useState([]);
  const [loading, setLoading] = useState(false);

  const getToken = () => localStorage.getItem("access_token");

  const fetchFavorites = async () => {
    const token = getToken();

    if (!token) {
      setFavorites([]);
      return;
    }

    setLoading(true);

    try {
      const response = await axios.get(`${API_URL}/`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      setFavorites(response.data.favorites || []);
    } catch (error) {
      console.error("Error fetching favorites:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (authLoading) return;

    if (isAuthenticated) {
      fetchFavorites();
    } else {
      setFavorites([]);
    }
  }, [isAuthenticated, authLoading, user]);

  const addFavorite = async (productId) => {
    const token = getToken();

    await axios.post(
      `${API_URL}/`,
      { product_id: productId },
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      },
    );

    await fetchFavorites();
  };

  const removeFavorite = async (productId) => {
    const token = getToken();

    await axios.delete(`${API_URL}/${productId}`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    await fetchFavorites();
  };

  const isFavorite = (productId) => {
    return favorites.some((product) => product.id === productId);
  };

  return (
    <FavoritesContext.Provider
      value={{
        favorites,
        loading,
        addFavorite,
        removeFavorite,
        isFavorite,
        fetchFavorites,
      }}
    >
      {children}
    </FavoritesContext.Provider>
  );
}

export function useFavorites() {
  return useContext(FavoritesContext);
}
