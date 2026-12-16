import { useCallback, useState } from "react";
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  useColorScheme,
} from "react-native";

import { useFocusEffect } from "expo-router";
import { Colors } from "@/constants/theme";
import { getEntries } from "@/services/api";
import { SafeAreaView } from "react-native-safe-area-context";

export default function EntriesScreen() {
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

  if (loading) {
    return (
      <SafeAreaView style={styles.container} edges={["top"]}>
        <Text style={styles.statusText}>Loading entries...</Text>
      </SafeAreaView>
    );
  }

  if (error) {
    return (
      <SafeAreaView style={styles.container} edges={["top"]}>
        <Text style={styles.errorText}>{error}</Text>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safeArea} edges={["top"]}>
      <ScrollView
        style={styles.container}
        contentContainerStyle={styles.scrollContent}
      >
        <Text style={styles.title}>My Entries</Text>

        {entries.map((entry) => (
          <View key={entry.id} style={styles.entry}>
            <View>
              <Text style={styles.date}>{entry.date}</Text>

              <Text style={styles.details}>
                {entry.hours_worked} hours × ${entry.hourly_rate}/hour
              </Text>
            </View>

            <Text style={styles.amount}>
              ${(entry.hours_worked * entry.hourly_rate).toFixed(2)}
            </Text>
          </View>
        ))}
      </ScrollView>
    </SafeAreaView>
  );
}

const createStyles = (colors: (typeof Colors)[keyof typeof Colors]) =>
  StyleSheet.create({
    safeArea: {
      flex: 1,
      backgroundColor: colors.background,
    },

    container: {
      flex: 1,
      padding: 24,
      backgroundColor: colors.background,
    },

    scrollContent: {
      paddingBottom: 100,
    },

    title: {
      fontSize: 28,
      fontWeight: "700",
      marginBottom: 24,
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

    date: {
      fontSize: 16,
      fontWeight: "600",
      color: colors.text,
    },

    details: {
      marginTop: 4,
      fontSize: 14,
      color: colors.textSecondary,
    },

    amount: {
      fontSize: 16,
      fontWeight: "600",
      color: colors.text,
    },

    statusText: {
      fontSize: 16,
      color: colors.textSecondary,
    },

    errorText: {
      fontSize: 16,
      color: colors.text,
    },
  });
