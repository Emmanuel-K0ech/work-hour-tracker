import { getAccessKey } from "./auth";

const API_URL =
  process.env.EXPO_PUBLIC_API_URL || "http://localhost:8000";

  export async function validateAccessKey(
  accessKey: string
): Promise<boolean> {
  const response = await fetch(`${API_URL}/entries`, {
    method: "GET",
    headers: {
      Authorization: `Bearer ${accessKey}`,
    },
  });

  if (response.status === 401) {
    return false;
  }

  if (!response.ok) {
    throw new Error("Unable to connect to the backend");
  }

  return true;
}

async function authenticatedFetch(
  path: string,
  options: RequestInit = {}
) {
  const accessKey = await getAccessKey();

  if (!accessKey) {
    throw new Error("Authentication required");
  }

  const headers = new Headers(options.headers);

  headers.set("Authorization", `Bearer ${accessKey}`);

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    throw new Error("Invalid or expired access key");
  }

  return response;
}

export async function saveEntry(data: {
  date: string;
  hours_worked: number;
  hourly_rate: number;
}) {
  const response = await authenticatedFetch("/entries", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    throw new Error("Failed to save entry");
  }

  return response.json();
}

export async function getEntries() {
  const response = await authenticatedFetch("/entries");

  if (!response.ok) {
    throw new Error("Failed to fetch entries");
  }

  return response.json();
}

export async function getSummary(
  startDate: string,
  endDate: string
) {
  const response = await authenticatedFetch(
    `/summary?start_date=${startDate}&end_date=${endDate}`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch summary");
  }

  return response.json();
}

export async function sendMessage(message: string) {
  const response = await authenticatedFetch("/agent", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      message,
    }),
  });

  if (!response.ok) {
    throw new Error("Failed to send message");
  }

  return response.json();
}