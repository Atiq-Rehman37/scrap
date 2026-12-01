
import api from "./api";
import {
  saveToken,
  getToken,
  removeToken,
} from "./tokenStorage";

export const registerUser = async (userData) => {
  const response = await api.post("/auth/register", userData);

  await saveToken(response.data.access_token);

  return response.data;
};

export const loginUser = async (credentials) => {
  const response = await api.post("/auth/login", credentials);

  await saveToken(response.data.access_token);

  return response.data;
};

export const getCurrentUser = async () => {
  const token = await getToken();

  if (!token) {
    return null;
  }

  const response = await api.get("/auth/me", {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  return response.data;
};

export const logoutUser = async () => {
  await removeToken();
};

export const updateProfile = async (profileData) => {
  const token = await getToken();

  const response = await api.put("/auth/me", profileData, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  return response.data;
};
