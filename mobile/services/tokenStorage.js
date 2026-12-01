
import { Platform } from "react-native";
import * as SecureStore from "expo-secure-store";

export const saveToken = async (token) => {
  if (Platform.OS === "web") {
    localStorage.setItem("access_token", token);
  } else {
    await SecureStore.setItemAsync("access_token", token);
  }
};

export const getToken = async () => {
  if (Platform.OS === "web") {
    return localStorage.getItem("access_token");
  }

  return await SecureStore.getItemAsync("access_token");
};

export const removeToken = async () => {
  if (Platform.OS === "web") {
    localStorage.removeItem("access_token");
  } else {
    await SecureStore.deleteItemAsync("access_token");
  }
};
