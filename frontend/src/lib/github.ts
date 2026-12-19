import { apiRequest } from "@/lib/api";
import type { Repository } from "@/stores/repository-store";

export type GitHubRepositoriesResponse = {
  connected: boolean;
  github_login: string | null;
  repositories: Repository[];
};

export type GitHubConnectResponse = {
  authorization_url: string;
};

export function beginGitHubConnection() {
  return apiRequest<GitHubConnectResponse>("/api/v1/github/connect", {
    method: "POST"
  });
}

export function getGitHubRepositories() {
  return apiRequest<GitHubRepositoriesResponse>("/api/v1/github/repositories");
}
