import {
  apiRequest,
  clearAccessToken,
  storeAccessToken
} from "@/lib/api";

export type AuthUser = {
  id: string;
  email: string;
  display_name: string;
  created_at: string;
  github_connected: boolean;
  github_login: string | null;
  github_connected_at: string | null;
};

export type AuthResponse = {
  user: AuthUser;
};

export type TokenResponse = AuthResponse & {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
};

async function authenticate(
  path: string,
  body: Record<string, string>
): Promise<TokenResponse> {
  const response = await apiRequest<TokenResponse>(
    path,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    },
    { authenticated: false }
  );
  storeAccessToken(response.access_token);
  return response;
}

export function signIn(email: string, password: string) {
  return authenticate("/api/v1/auth/signin", { email, password });
}

export function signUp(
  displayName: string,
  email: string,
  password: string
) {
  return authenticate("/api/v1/auth/signup", {
    display_name: displayName,
    email,
    password
  });
}

export function getCurrentUser() {
  return apiRequest<AuthResponse>("/api/v1/auth/me");
}

export async function signOut(): Promise<void> {
  try {
    await apiRequest<{ message: string }>("/api/v1/auth/signout", {
      method: "POST"
    });
  } finally {
    clearAccessToken();
  }
}
