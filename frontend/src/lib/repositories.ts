import { apiRequest } from "@/lib/api";
import type { Repository } from "@/stores/repository-store";

export type ImportedRepository = {
  id: string;
  name: string;
  full_name: string;
  source_type: "public_url" | "zip";
  source_url: string | null;
  description: string | null;
  default_branch: string | null;
  file_count: number;
  total_size_bytes: number;
  created_at: string;
};

export type RepositoryImportResponse = {
  repository: ImportedRepository;
  files_imported: number;
  files_skipped: number;
};

export function getImportedRepositories() {
  return apiRequest<{ repositories: ImportedRepository[] }>("/api/v1/repositories");
}

export function importPublicRepository(repositoryUrl: string) {
  return apiRequest<RepositoryImportResponse>("/api/v1/repositories/import-url", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repository_url: repositoryUrl })
  });
}

export function uploadRepositoryZip(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  return apiRequest<RepositoryImportResponse>("/api/v1/repositories/upload", {
    method: "POST",
    body: formData
  });
}

export function toWorkspaceRepository(
  imported: ImportedRepository
): Repository {
  return {
    id: imported.id,
    name: imported.name,
    full_name: imported.full_name,
    owner: null,
    source_type: imported.source_type,
    private: null,
    html_url: imported.source_url,
    description: imported.description,
    language: null,
    default_branch: imported.default_branch,
    branch_count: null,
    created_at: null,
    updated_at: imported.created_at,
    pushed_at: null,
    file_count: imported.file_count
  };
}
