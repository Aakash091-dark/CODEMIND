"use client";

import type { Repository } from "@/stores/repository-store";

export function repositoryKey(repository: Repository): string {
  return `${repository.source_type}:${repository.id}`;
}

export function RepositoryPicker({
  repositories,
  value,
  onChange,
  disabled = false
}: {
  repositories: Repository[];
  value: string;
  onChange: (repositoryKey: string) => void;
  disabled?: boolean;
}) {
  return (
    <label className="intelligence-repository-picker">
      <span>Repository</span>
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        disabled={disabled || repositories.length === 0}
      >
        {repositories.length === 0 ? (
          <option value="">No repositories available</option>
        ) : (
          repositories.map((repository) => (
            <option
              key={repositoryKey(repository)}
              value={repositoryKey(repository)}
            >
              {repository.full_name}
              {repository.source_type !== "github"
                ? ` · ${repository.source_type === "zip" ? "ZIP upload" : "Imported"}`
                : repository.private
                  ? " · Private"
                  : " · Public"}
            </option>
          ))
        )}
      </select>
      <span className="intelligence-repository-count">
        {repositories.length} available
      </span>
    </label>
  );
}
