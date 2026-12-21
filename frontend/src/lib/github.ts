import { apiRequest } from "@/lib/api";
import type { Repository } from "@/stores/repository-store";

export type GitHubRepository = Omit<
  Repository,
  "source_type" | "file_count"
> & {
  id: number;
};

export type GitHubRepositoriesResponse = {
  connected: boolean;
  github_login: string | null;
  repositories: GitHubRepository[];
};

export type GitHubConnectResponse = {
  authorization_url: string;
};

export type GitHubOAuthConfiguration = {
  configured: boolean;
  redirect_uri: string;
  homepage_url: string;
};

export function getGitHubConfiguration() {
  return apiRequest<GitHubOAuthConfiguration>("/api/v1/github/configuration");
}

export function saveGitHubConfiguration(clientId: string, clientSecret: string) {
  return apiRequest<GitHubOAuthConfiguration>("/api/v1/github/configuration", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      client_id: clientId,
      client_secret: clientSecret
    })
  });
}

export function beginGitHubConnection() {
  return apiRequest<GitHubConnectResponse>("/api/v1/github/connect", {
    method: "POST"
  });
}

export function getGitHubRepositories() {
  return apiRequest<GitHubRepositoriesResponse>("/api/v1/github/repositories");
}
