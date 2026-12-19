const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const accessTokenStorageKey = "codemind_access_token";

export function storeAccessToken(token: string): void {
  if (typeof window !== "undefined") {
    window.sessionStorage.setItem(accessTokenStorageKey, token);
  }
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.sessionStorage.getItem(accessTokenStorageKey);
}

export function clearAccessToken(): void {
  if (typeof window !== "undefined") {
    window.sessionStorage.removeItem(accessTokenStorageKey);
  }
}

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export async function apiRequest<T>(
  path: string,
  init?: RequestInit,
  options: { authenticated?: boolean } = {}
): Promise<T> {
  const headers = new Headers(init?.headers);
  headers.set("Accept", "application/json");
  const authenticated = options.authenticated !== false;
  const token = authenticated ? getAccessToken() : null;
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const response = await fetch(new URL(path, apiBaseUrl), {
    ...init,
    headers
  });

  if (!response.ok) {
    if (response.status === 401 && authenticated && token) {
      clearAccessToken();
    }
    const body = await response.text();
    if (body) {
      try {
        const error = JSON.parse(body) as { detail?: unknown };
        if (typeof error.detail === "string") {
          throw new ApiError(error.detail, response.status);
        }
      } catch (error) {
        if (error instanceof ApiError) throw error;
        if (!(error instanceof SyntaxError)) throw error;
      }
    }
    throw new ApiError(
      `The request failed (${response.status}). Please try again.`,
      response.status
    );
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
