import * as SecureStore from "expo-secure-store";

const ACCESS_KEY_NAME = "work_hour_tracker_access_key";

export async function saveAccessKey(key: string): Promise<void> {
  await SecureStore.setItemAsync(ACCESS_KEY_NAME, key);
}

export async function getAccessKey(): Promise<string | null> {
  return await SecureStore.getItemAsync(ACCESS_KEY_NAME);
}

export async function removeAccessKey(): Promise<void> {
  await SecureStore.deleteItemAsync(ACCESS_KEY_NAME);
}
