import React from "react";
import {
  View,
  Text,
  ScrollView,
  TouchableOpacity,
  StyleSheet,
  StatusBar,
} from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { useRouter } from "expo-router";

import colors from "../../constants/colors";
import { useAuth } from "../../context/AuthContext";

export default function ProfileScreen() {
  const router = useRouter();
  const { user, logout } = useAuth();

  const accountItems = [
    {
      id: "personal",
      title: "Personal Details",
      subtitle: "Manage your account information",
      icon: "person-outline",
    },
    {
      id: "favorites",
      title: "Saved Products",
      subtitle: "View your favorite products",
      icon: "heart-outline",
    },
  ];

  const supportItems = [
    {
      id: "notifications",
      title: "Notifications",
      subtitle: "Manage your notifications",
      icon: "notifications-outline",
    },
    {
      id: "help",
      title: "Help & Support",
      subtitle: "Get help when you need it",
      icon: "help-circle-outline",
    },
    {
      id: "about",
      title: "About PriceWise",
      subtitle: "Learn more about PriceWise",
      icon: "information-circle-outline",
    },
  ];

  const handleMenuPress = (id) => {
    if (id === "personal") {
      router.push("/edit-profile");
    } else if (id === "favorites") {
      router.push("/(tabs)/favorites");
    }
  };

  const handleLogout = async () => {
    await logout();
    router.replace("/(auth)/login");
  };

  const renderMenuItems = (items) =>
    items.map((item, index) => (
      <TouchableOpacity
        key={item.id}
        style={[
          styles.menuItem,
          index === items.length - 1 && styles.lastMenuItem,
        ]}
        activeOpacity={0.7}
        onPress={() => handleMenuPress(item.id)}
      >
        <View style={styles.menuIconContainer}>
          <Ionicons name={item.icon} size={20} color={colors.primary} />
        </View>

        <View style={styles.menuTextContainer}>
          <Text style={styles.menuTitle}>{item.title}</Text>
          <Text style={styles.menuSubtitle}>{item.subtitle}</Text>
        </View>

        <Ionicons
          name="chevron-forward"
          size={18}
          color={colors.secondaryText}
        />
      </TouchableOpacity>
    ));

  return (
    <View style={styles.container}>
      <StatusBar backgroundColor={colors.background} barStyle="dark-content" />

      <ScrollView
        showsVerticalScrollIndicator={false}
        contentContainerStyle={styles.scrollContent}
      >
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>My Profile</Text>
          <Text style={styles.headerSubtitle}>
            Manage your account and preferences
          </Text>
        </View>

        {/* Profile Card */}
        <View style={styles.profileCard}>
          <View style={styles.profileTop}>
            <View style={styles.avatar}>
              <Ionicons name="person" size={35} color={colors.primary} />
            </View>

            <View style={styles.memberBadge}>
              <Ionicons
                name="checkmark-circle"
                size={13}
                color={colors.white}
              />
              <Text style={styles.memberBadgeText}>PRICEWISE MEMBER</Text>
            </View>
          </View>

          <Text style={styles.userName}>{user?.full_name || "User"}</Text>

          <Text style={styles.userEmail}>
            {user?.email || "No email available"}
          </Text>

          <View style={styles.cardDivider} />

          <TouchableOpacity
            style={styles.editButton}
            activeOpacity={0.8}
            onPress={() => router.push("/edit-profile")}
          >
            <Ionicons name="create-outline" size={17} color={colors.primary} />
            <Text style={styles.editButtonText}>Edit Profile</Text>
          </TouchableOpacity>
        </View>

        {/* Account Section */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Account</Text>

          <View style={styles.menuCard}>{renderMenuItems(accountItems)}</View>
        </View>

        {/* Support Section */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Preferences & Support</Text>

          <View style={styles.menuCard}>{renderMenuItems(supportItems)}</View>
        </View>

        {/* Logout */}
        <TouchableOpacity
          style={styles.logoutButton}
          activeOpacity={0.7}
          onPress={handleLogout}
        >
          <Ionicons name="log-out-outline" size={20} color="#DC3545" />
          <Text style={styles.logoutText}>Logout</Text>
        </TouchableOpacity>

        <Text style={styles.footerText}>
          PriceWise — Smart Shopping, Better Decisions
        </Text>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
  },

  scrollContent: {
    paddingHorizontal: 20,
    paddingTop: 55,
    paddingBottom: 45,
  },

  header: {
    marginBottom: 28,
    marginTop: 5,
  },

  headerTitle: {
    fontSize: 24,
    fontWeight: "700",
    color: colors.text,
  },

  headerSubtitle: {
    fontSize: 12,
    color: colors.secondaryText,
    marginTop: 6,
  },

  profileCard: {
    backgroundColor: colors.primary,
    borderRadius: 22,
    padding: 24,
    marginBottom: 30,
    elevation: 5,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.12,
    shadowRadius: 7,
  },

  profileTop: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: 20,
  },

  avatar: {
    width: 66,
    height: 66,
    borderRadius: 33,
    backgroundColor: colors.white,
    alignItems: "center",
    justifyContent: "center",
  },

  memberBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "rgba(255,255,255,0.18)",
    paddingHorizontal: 10,
    paddingVertical: 7,
    borderRadius: 20,
    gap: 5,
  },

  memberBadgeText: {
    color: colors.white,
    fontSize: 9,
    fontWeight: "700",
    letterSpacing: 0.4,
  },

  userName: {
    color: colors.white,
    fontSize: 20,
    fontWeight: "700",
    marginBottom: 6,
  },

  userEmail: {
    color: "#E0F2F1",
    fontSize: 13,
    marginBottom: 18,
  },

  cardDivider: {
    height: 1,
    backgroundColor: "rgba(255,255,255,0.22)",
    marginBottom: 18,
  },

  editButton: {
    backgroundColor: colors.white,
    borderRadius: 12,
    paddingVertical: 12,
    paddingHorizontal: 17,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    alignSelf: "flex-start",
    gap: 8,
  },

  editButtonText: {
    color: colors.primary,
    fontSize: 13,
    fontWeight: "700",
  },

  section: {
    marginBottom: 26,
  },

  sectionTitle: {
    fontSize: 16,
    fontWeight: "700",
    color: colors.text,
    marginBottom: 13,
  },

  menuCard: {
    backgroundColor: colors.white,
    borderRadius: 17,
    paddingHorizontal: 15,
    elevation: 2,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.04,
    shadowRadius: 4,
  },

  menuItem: {
    flexDirection: "row",
    alignItems: "center",
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },

  lastMenuItem: {
    borderBottomWidth: 0,
  },

  menuIconContainer: {
    width: 41,
    height: 41,
    borderRadius: 12,
    backgroundColor: "#E8F5F4",
    alignItems: "center",
    justifyContent: "center",
    marginRight: 12,
  },

  menuTextContainer: {
    flex: 1,
  },

  menuTitle: {
    fontSize: 13,
    fontWeight: "600",
    color: colors.text,
  },

  menuSubtitle: {
    fontSize: 10,
    color: colors.secondaryText,
    marginTop: 5,
  },

  logoutButton: {
    backgroundColor: colors.white,
    borderRadius: 15,
    padding: 17,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 9,
    marginTop: 1,
  },

  logoutText: {
    color: "#DC3545",
    fontSize: 14,
    fontWeight: "700",
  },

  footerText: {
    textAlign: "center",
    color: colors.secondaryText,
    fontSize: 10,
    marginTop: 27,
  },
});
