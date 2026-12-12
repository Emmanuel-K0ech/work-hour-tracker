import * as SecureStore from "expo-secure-store";

const ACCESS_KEY_NAME = "work_hour_tracker_access_key";

type SessionListener = () => void;

const sessionListeners = new Set<SessionListener>();

export async function saveAccessKey(key: string): Promise<void> {
  await SecureStore.setItemAsync(ACCESS_KEY_NAME, key);
}

export async function getAccessKey(): Promise<string | null> {
  return await SecureStore.getItemAsync(ACCESS_KEY_NAME);
}

export async function removeAccessKey(): Promise<void> {
  await SecureStore.deleteItemAsync(ACCESS_KEY_NAME);
}

export function subscribeToSessionInvalidation(
  listener: SessionListener
): () => void {
  sessionListeners.add(listener);

  return () => {
    sessionListeners.delete(listener);
  };
}

export async function invalidateSession(
  rejectedKey: string
): Promise<void> {
  const currentKey = await getAccessKey();

  if (currentKey !== rejectedKey) {
    return;
  }

  try {
    await removeAccessKey();
  } finally {
    sessionListeners.forEach((listener) => listener());
  }
}
