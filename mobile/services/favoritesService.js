
import api from "./api";
import { getToken } from "./tokenStorage";

const getAuthHeaders = async () => {
  const token = await getToken();

  if (!token) {
    throw new Error("Please login to continue.");
  }

  return {
    Authorization: `Bearer ${token}`,
  };
};

// Get logged-in user's favorites
export const getFavorites = async () => {
  const headers = await getAuthHeaders();

  const response = await api.get("/favorites/", { headers });

  return response.data;
};

// Add product to favorites
export const addFavorite = async (productId) => {
  const headers = await getAuthHeaders();

  const response = await api.post(
    "/favorites/",
    { product_id: productId },
    { headers }
  );

  return response.data;
};

// Remove product from favorites
export const removeFavorite = async (productId) => {
  const headers = await getAuthHeaders();

  const response = await api.delete(
    `/favorites/${productId}`,
    { headers }
  );

  return response.data;
};
