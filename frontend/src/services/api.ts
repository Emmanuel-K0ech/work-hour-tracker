import { getAccessKey, invalidateSession } from "./auth";

function getApiUrl(): string {
  const configuredUrl = process.env.EXPO_PUBLIC_API_URL;

  if (!configuredUrl) {
    throw new Error("Backend URL is not configured");
  }

  const url = new URL(configuredUrl);

  if (url.protocol !== "https:") {
    throw new Error("A secure HTTPS connection is required");
  }

  return url.toString().replace(/\/+$/, "");
}

export class AuthenticationError extends Error {
  constructor() {
    super("Invalid or revoked access key. Please sign in again.");
    this.name = "AuthenticationError";
  }
}

function handleRateLimit(response: Response): void {
  if (response.status === 429) {
    const retryAfter = Number(
      response.headers.get("Retry-After")
    );

    if (Number.isFinite(retryAfter) && retryAfter > 0) {
      throw new Error(
        `Too many requests. Please try again in ${retryAfter} seconds.`
      );
    }

    throw new Error(
      "Too many requests. Please wait before trying again."
    );
  }
}

export async function validateAccessKey(
  accessKey: string
): Promise<boolean> {
  const response = await fetch(`${getApiUrl()}/entries`, {
    method: "GET",
    headers: {
      Authorization: `Bearer ${accessKey}`,
    },
  });

  if (response.status === 401) {
    return false;
  }

  handleRateLimit(response);

  if (!response.ok) {
    throw new Error("Unable to connect to the backend");
  }

  return true;
}

async function authenticatedFetch(
  path: string,
  options: RequestInit = {}
) {
  const apiUrl = getApiUrl();
  const accessKey = await getAccessKey();

  if (!accessKey) {
    throw new AuthenticationError();
  }

  const headers = new Headers(options.headers);

  headers.set("Authorization", `Bearer ${accessKey}`);

  const response = await fetch(`${apiUrl}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    await invalidateSession(accessKey);
    throw new AuthenticationError();
  }

  handleRateLimit(response);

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

  const result = await response.json();

  if (result.success !== true) {
    throw new Error(
      typeof result.message === "string" && result.message
        ? result.message
        : "Failed to save entry"
    );
  }

  return result;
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
    `/summary?start_date=${encodeURIComponent(startDate)}&end_date=${encodeURIComponent(endDate)}`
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
    body: JSON.stringify({ message }),
  });

  if (!response.ok) {
    throw new Error("Failed to send message");
  }

  return response.json();
}
