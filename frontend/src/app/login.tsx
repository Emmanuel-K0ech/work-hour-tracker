import { useState } from "react";
import {
  View,
  Text,
  TextInput,
  Pressable,
  StyleSheet,
  useColorScheme,
  ActivityIndicator,
} from "react-native";

import { Colors } from "@/constants/theme";
import { useAuth } from "@/context/auth-context";
import { SafeAreaView } from "react-native-safe-area-context";

export default function LoginScreen() {
  const colorScheme = useColorScheme();
  const colors = Colors[colorScheme === "dark" ? "dark" : "light"];
  const styles = createStyles(colors);
  const { signIn } = useAuth();

  const [accessKey, setAccessKey] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLogin = async () => {
    const key = accessKey.trim();

    if (!key) {
      setError("Please enter your access key.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const valid = await signIn(key);

      if (!valid) {
        setError("Invalid access key.");
        return;
      }

      setAccessKey("");
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Unable to authenticate. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        <Text style={styles.title}>Work Hour Tracker</Text>

        <Text style={styles.subtitle}>Enter your access key to continue.</Text>

        <TextInput
          style={styles.input}
          placeholder="Access key"
          placeholderTextColor={colors.textSecondary}
          value={accessKey}
          onChangeText={setAccessKey}
          secureTextEntry
          autoCapitalize="none"
          autoCorrect={false}
          editable={!loading}
        />

        {error !== "" && <Text style={styles.error}>{error}</Text>}

        <Pressable
          style={[styles.button, loading && { opacity: 0.6 }]}
          onPress={handleLogin}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color={colors.background} />
          ) : (
            <Text style={styles.buttonText}>Unlock Application</Text>
          )}
        </Pressable>

        <Text style={styles.footer}>
          Your access key is stored securely on your device.
        </Text>
      </View>
    </SafeAreaView>
  );
}

const createStyles = (colors: (typeof Colors)[keyof typeof Colors]) =>
  StyleSheet.create({
    container: {
      flex: 1,
      backgroundColor: colors.background,
      justifyContent: "center",
      padding: 24,
    },

    content: {
      width: "100%",
      maxWidth: 420,
      alignSelf: "center",
    },

    title: {
      fontSize: 28,
      fontWeight: "700",
      color: colors.text,
      textAlign: "center",
    },

    subtitle: {
      fontSize: 16,
      color: colors.textSecondary,
      textAlign: "center",
      marginTop: 12,
      marginBottom: 32,
    },

    input: {
      backgroundColor: colors.backgroundElement,
      color: colors.text,
      padding: 16,
      borderRadius: 10,
      fontSize: 16,
      marginBottom: 16,
    },

    button: {
      backgroundColor: colors.text,
      padding: 16,
      borderRadius: 10,
      alignItems: "center",
    },

    buttonText: {
      color: colors.background,
      fontSize: 16,
      fontWeight: "600",
    },

    error: {
      color: colors.background === "#000000" ? "#F87171" : "#B91C1C",
      marginBottom: 16,
    },

    footer: {
      fontSize: 13,
      color: colors.textSecondary,
      textAlign: "center",
      marginTop: 24,
    },
  });
