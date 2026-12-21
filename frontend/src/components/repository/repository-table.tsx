"use client";

import { useEffect, useState } from "react";
import {
  ChevronLeft,
  ChevronRight,
  ExternalLink,
  Github,
  LockKeyhole
} from "lucide-react";
import type { Repository } from "@/stores/repository-store";

const PAGE_SIZE = 10;

function formatDate(value: string | null): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric"
  }).format(date);
}

function ownerName(repository: Repository): string {
  if (repository.owner) return repository.owner;
  const [owner] = repository.full_name.split("/");
  return owner !== repository.full_name ? owner : "—";
}

export function RepositoryTable({
  repositories
}: {
  repositories: Repository[];
}) {
  const [currentPage, setCurrentPage] = useState(1);
  const pageCount = Math.max(1, Math.ceil(repositories.length / PAGE_SIZE));
  const page = Math.min(currentPage, pageCount);
  const firstRepositoryIndex = (page - 1) * PAGE_SIZE;
  const visibleRepositories = repositories.slice(
    firstRepositoryIndex,
    firstRepositoryIndex + PAGE_SIZE
  );

  useEffect(() => {
    setCurrentPage(1);
  }, [repositories.length]);

  return (
    <div className="repository-table-container">
      <div className="repository-table-scroll">
        <table className="repository-table">
          <thead>
            <tr>
              <th scope="col">Repository</th>
              <th scope="col">Owner</th>
              <th scope="col">Branches</th>
              <th scope="col">Created</th>
              <th scope="col">Last updated</th>
              <th scope="col">Access</th>
            </tr>
          </thead>
          <tbody>
            {visibleRepositories.map((repository) => (
              <tr key={`${repository.source_type}-${repository.id}`}>
                <td>
                  <div className="repository-table-identity">
                    {repository.html_url ? (
                      <a
                        className="repository-table-github-link"
                        href={repository.html_url}
                        target="_blank"
                        rel="noreferrer"
                        aria-label={`Open ${repository.full_name} on GitHub`}
                      >
                        <Github size={16} />
                      </a>
                    ) : (
                      <span className="repository-table-github-icon">
                        <Github size={16} />
                      </span>
                    )}
                    <div className="repository-table-name">
                      {repository.html_url ? (
                        <a
                          href={repository.html_url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          {repository.name}
                          <ExternalLink size={12} />
                        </a>
                      ) : (
                        <strong>{repository.name}</strong>
                      )}
                      <span>
                        {repository.language ?? (
                          repository.source_type === "zip"
                            ? "ZIP upload"
                            : repository.source_type === "public_url"
                              ? "Public URL import"
                              : "Language not detected"
                        )}
                        {repository.default_branch
                          ? ` · ${repository.default_branch}`
                          : ""}
                      </span>
                    </div>
                  </div>
                </td>
                <td className="repository-table-owner">{ownerName(repository)}</td>
                <td>
                  {repository.branch_count === null
                    ? "—"
                    : `${repository.branch_count} ${repository.branch_count === 1 ? "branch" : "branches"}`}
                </td>
                <td>{formatDate(repository.created_at)}</td>
                <td>
                  {repository.source_type === "github"
                    ? formatDate(repository.updated_at)
                    : `Imported ${formatDate(repository.updated_at)}`}
                </td>
                <td>
                  {repository.private === true ? (
                    <span className="repository-table-badge private">
                      <LockKeyhole size={12} /> Private
                    </span>
                  ) : repository.private === false ? (
                    <span className="repository-table-badge public">Public</span>
                  ) : (
                    <span className="repository-table-badge imported">
                      {repository.source_type === "zip" ? "ZIP" : "Imported"}
                    </span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="repository-table-pagination">
        <span className="repository-pagination-info">
          Showing {repositories.length === 0 ? 0 : firstRepositoryIndex + 1}–
          {Math.min(firstRepositoryIndex + PAGE_SIZE, repositories.length)} of{" "}
          {repositories.length} repositories
        </span>
        <div className="repository-pagination-controls">
          <button
            type="button"
            className="repository-pagination-button"
            aria-label="Previous page"
            onClick={() => setCurrentPage(page - 1)}
            disabled={page === 1}
          >
            <ChevronLeft size={14} />
            Previous
          </button>
          <span aria-live="polite">
            Page {page} of {pageCount}
          </span>
          <button
            type="button"
            className="repository-pagination-button"
            aria-label="Next page"
            onClick={() => setCurrentPage(page + 1)}
            disabled={page === pageCount}
          >
            Next
            <ChevronRight size={14} />
          </button>
        </div>
      </div>
    </div>
  );
}
