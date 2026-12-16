import { useState } from "react";
import {
  StyleSheet,
  Text,
  View,
  TextInput,
  Pressable,
  Platform,
  Alert,
  useColorScheme,
} from "react-native";
import { Colors } from "@/constants/theme";
import DateTimePicker from "@react-native-community/datetimepicker";
import { router } from "expo-router";
import { saveEntry } from "@/services/api";

export default function AddEntryScreen() {
  const colorScheme = useColorScheme();
  const colors = Colors[colorScheme === "dark" ? "dark" : "light"];
  const styles = createStyles(colors);
  const [date, setDate] = useState(new Date());
  const [showDatePicker, setShowDatePicker] = useState(false);

  const [hoursWorked, setHoursWorked] = useState("");
  const [hourlyRate, setHourlyRate] = useState("");

  const handleSave = async () => {
    const hours = Number(hoursWorked);
    const rate = Number(hourlyRate);

    if (!hoursWorked || !hourlyRate) {
      alert("Please enter hours worked and hourly rate.");
      return;
    }

    if (hours <= 0) {
      alert("Hours worked must be greater than 0.");
      return;
    }

    if (rate <= 0) {
      alert("Hourly rate must be greater than 0.");
      return;
    }

    console.log({
      date: formatDateForInput(date),
      hours_worked: hours,
      hourly_rate: rate,
    });

    try {
      await saveEntry({
        date: formatDateForInput(date),
        hours_worked: hours,
        hourly_rate: rate,
      });

      if (Platform.OS === "web") {
        alert("Entry saved successfully!");
        router.replace("/");
      } else {
        Alert.alert("Success", "Entry saved successfully!", [
          {
            text: "OK",
            onPress: () => router.replace("/"),
          },
        ]);
      }
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Failed to save entry.";

      if (Platform.OS === "web") {
        alert(message);
      } else {
        Alert.alert("Unable to save entry", message);
      }
    }
  };

  const formatDateForInput = (value: Date) => {
    const year = value.getFullYear();
    const month = String(value.getMonth() + 1).padStart(2, "0");
    const day = String(value.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
  };

  const handleDateChange = (selectedDate: Date) => {
    setShowDatePicker(false);
    setDate(selectedDate);
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Add Work Entry</Text>

      {/* Date */}
      <Text style={styles.label}>Date</Text>

      {Platform.OS === "web" ? (
        <input
          type="date"
          value={formatDateForInput(date)}
          onChange={(event) => {
            if (event.target.value) {
              setDate(new Date(`${event.target.value}T00:00:00`));
            }
          }}
          style={styles.webDateInput}
        />
      ) : (
        <>
          <Pressable
            style={styles.input}
            onPress={() => setShowDatePicker(true)}
          >
            <Text style={styles.dateText}>{date.toLocaleDateString()}</Text>
          </Pressable>

          {showDatePicker && (
            <DateTimePicker
              value={date}
              mode="date"
              display="default"
              onValueChange={(_event, selectedDate) => {
                handleDateChange(selectedDate);
              }}
              onDismiss={() => setShowDatePicker(false)}
            />
          )}
        </>
      )}

      {/* Hours */}
      <Text style={styles.label}>Hours Worked</Text>

      <TextInput
        style={styles.input}
        value={hoursWorked}
        onChangeText={setHoursWorked}
        placeholder="e.g. 8.5"
        placeholderTextColor={colors.textSecondary}
        keyboardType="decimal-pad"
      />

      {/* Hourly Rate */}
      <Text style={styles.label}>Hourly Rate</Text>

      <TextInput
        style={styles.input}
        value={hourlyRate}
        onChangeText={setHourlyRate}
        placeholder="e.g. 10"
        placeholderTextColor={colors.textSecondary}
        keyboardType="decimal-pad"
      />

      {/* Save */}
      <Pressable style={styles.saveButton} onPress={handleSave}>
        <Text style={styles.saveButtonText}>Save Entry</Text>
      </Pressable>
    </View>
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
      marginBottom: 32,
      color: colors.text,
    },

    label: {
      fontSize: 16,
      fontWeight: "600",
      marginBottom: 8,
      marginTop: 16,
      color: colors.text,
    },

    input: {
      borderWidth: 1,
      borderColor: colors.textSecondary,
      borderRadius: 8,
      padding: 14,
      fontSize: 16,
      color: colors.text,
      backgroundColor: colors.backgroundElement,
    },

    dateText: {
      fontSize: 16,
      color: colors.text,
    },

    webDateInput: {
      width: "100%",
      padding: 14,
      borderWidth: 1,
      borderColor: colors.textSecondary,
      borderRadius: 8,
      fontSize: 16,
      boxSizing: "border-box",
      color: colors.text,
      backgroundColor: colors.backgroundElement,
    },

    saveButton: {
      marginTop: 32,
      padding: 16,
      borderRadius: 10,
      backgroundColor: colors.text,
      alignItems: "center",
    },

    saveButtonText: {
      color: colors.background,
      fontSize: 16,
      fontWeight: "600",
    },
  });
