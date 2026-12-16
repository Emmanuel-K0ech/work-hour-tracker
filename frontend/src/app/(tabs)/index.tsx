import { useCallback, useState } from "react";
import {
  StyleSheet,
  Text,
  View,
  Pressable,
  useColorScheme,
} from "react-native";

import { Colors } from "@/constants/theme";
import { router, useFocusEffect } from "expo-router";
import { getEntries } from "@/services/api";
import { SafeAreaView } from "react-native-safe-area-context";

export default function HomeScreen() {
  const colorScheme = useColorScheme();
  const colors = Colors[colorScheme === "dark" ? "dark" : "light"];
  const styles = createStyles(colors);

  const [entries, setEntries] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useFocusEffect(
    useCallback(() => {
      let active = true;

      const loadEntries = async () => {
        setLoading(true);
        setError("");

        try {
          const response = await getEntries();

          if (response.success !== true) {
            throw new Error(response.message || "Failed to load entries.");
          }

          if (active) {
            setEntries(response.data);
          }
        } catch (error) {
          if (active) {
            setError(
              error instanceof Error
                ? error.message
                : "Failed to load entries.",
            );
          }
        } finally {
          if (active) {
            setLoading(false);
          }
        }
      };

      loadEntries();

      return () => {
        active = false;
      };
    }, []),
  );

  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");

  const today = `${year}-${month}-${day}`;

  const todayEntries = entries.filter((entry) => entry.date === today);

  const hoursToday = todayEntries.reduce(
    (total, entry) => total + entry.hours_worked,
    0,
  );

  const earningsToday = todayEntries.reduce(
    (total, entry) => total + entry.hours_worked * entry.hourly_rate,
    0,
  );

  const recentEntries = [...entries]
    .sort((a, b) => b.date.localeCompare(a.date))
    .slice(0, 2);

  return (
    <SafeAreaView style={styles.container} edges={["top"]}>
      <Text style={styles.title}>Work Hour Tracker</Text>

      <Text style={styles.subtitle}>Welcome back</Text>

      <View style={styles.cardsContainer}>
        <View style={styles.card}>
          <Text style={styles.cardValue}>
            {loading ? "..." : error ? "—" : hoursToday}
          </Text>
          <Text style={styles.cardLabel}>Hours Today</Text>
        </View>

        <View style={styles.card}>
          <Text style={styles.cardValue}>
            {loading ? "..." : error ? "—" : `$${earningsToday.toFixed(2)}`}
          </Text>
          <Text style={styles.cardLabel}>Earnings Today</Text>
        </View>
      </View>

      <Pressable
        style={styles.addButton}
        onPress={() => router.push("/add-entry")}
      >
        <Text style={styles.addButtonText}>+ Add Work Entry</Text>
      </Pressable>

      <Text style={styles.sectionTitle}>Recent Entries</Text>

      {loading && <Text style={styles.emptyText}>Loading entries...</Text>}

      {!loading && error !== "" && (
        <Text style={styles.errorText}>{error}</Text>
      )}

      {!loading && !error && recentEntries.length === 0 && (
        <Text style={styles.emptyText}>No work entries yet.</Text>
      )}

      {!loading &&
        !error &&
        recentEntries.map((entry) => (
          <View key={entry.id} style={styles.entry}>
            <View>
              <Text style={styles.entryDate}>{entry.date}</Text>

              <Text style={styles.entryDetails}>
                {entry.hours_worked} hours × ${entry.hourly_rate}/hour
              </Text>
            </View>

            <Text style={styles.entryAmount}>
              ${(entry.hours_worked * entry.hourly_rate).toFixed(2)}
            </Text>
          </View>
        ))}
    </SafeAreaView>
  );
}

const createStyles = (colors: (typeof Colors)[keyof typeof Colors]) =>
  StyleSheet.create({
    container: {
      flex: 1,
      padding: 24,
      backgroundColor: colors.background,
    },

    title: {
      fontSize: 28,
      fontWeight: "700",
      color: colors.text,
    },

    subtitle: {
      fontSize: 16,
      marginTop: 8,
      marginBottom: 24,
      color: colors.textSecondary,
    },

    cardsContainer: {
      flexDirection: "row",
      gap: 12,
    },

    card: {
      flex: 1,
      padding: 20,
      borderRadius: 12,
      backgroundColor: colors.backgroundElement,
    },

    cardValue: {
      fontSize: 24,
      fontWeight: "700",
      color: colors.text,
    },

    cardLabel: {
      marginTop: 6,
      fontSize: 14,
      color: colors.textSecondary,
    },

    addButton: {
      marginTop: 24,
      padding: 16,
      borderRadius: 10,
      backgroundColor: colors.text,
      alignItems: "center",
    },

    addButtonText: {
      color: colors.background,
      fontSize: 16,
      fontWeight: "600",
    },

    sectionTitle: {
      marginTop: 32,
      marginBottom: 12,
      fontSize: 20,
      fontWeight: "700",
      color: colors.text,
    },

    entry: {
      flexDirection: "row",
      justifyContent: "space-between",
      alignItems: "center",
      paddingVertical: 16,
      borderBottomWidth: 1,
      borderBottomColor: colors.backgroundSelected,
    },

    entryDate: {
      fontSize: 16,
      fontWeight: "600",
      color: colors.text,
    },

    entryDetails: {
      marginTop: 4,
      fontSize: 14,
      color: colors.textSecondary,
    },

    entryAmount: {
      fontSize: 16,
      fontWeight: "600",
      color: colors.text,
    },

    emptyText: {
      color: colors.textSecondary,
    },

    errorText: {
      fontSize: 16,
      color: colors.text,
    },
  });
