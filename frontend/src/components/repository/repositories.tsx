"use client";

import { Boxes, Github } from "lucide-react";
import type { Repository } from "@/stores/repository-store";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";
import { RepositoryTable } from "@/components/repository/repository-table";

type RepositoriesProps = {
  connected: boolean;
  repositories: Repository[];
  isLoading: boolean;
  error: string;
  connectionError: string;
  isConnecting: boolean;
  onConnect: () => void;
};

function RepositoryList({
  title,
  repositories
}: {
  title: string;
  repositories: Repository[];
}) {
  return (
    <section className="panel repository-panel">
      <div className="repository-list-heading">
        <h2>{title}</h2>
        <span>{repositories.length}</span>
      </div>
      <RepositoryTable repositories={repositories} />
    </section>
  );
}

export function Repositories({
  connected,
  repositories,
  isLoading,
  error,
  connectionError,
  isConnecting,
  onConnect
}: RepositoriesProps) {
  const githubRepositories = repositories.filter(
    (repository) => repository.source_type === "github"
  );
  const importedRepositories = repositories.filter(
    (repository) => repository.source_type !== "github"
  );

  return (
    <>
      <PageHeading
        eyebrow="WORKSPACE"
        title="Repositories"
        description="GitHub repositories and codebases imported into your workspace."
        action={connected ? (
          <div className="heading-action">
            <span className="github-connected"><Github size={14} /> Connected</span>
            <button
              className="button button-outline"
              onClick={onConnect}
              disabled={isConnecting}
            >
              {isConnecting ? "Connecting…" : "Reconnect"}
            </button>
          </div>
        ) : undefined}
      />
      {connectionError && <p className="auth-error" role="alert">{connectionError}</p>}
      {error && <p className="auth-error" role="alert">{error}</p>}
      {!connected && (
        <section className="panel">
          <EmptyState
            icon={Github}
            title="Connect GitHub to view authorized repositories"
            description="You can still import a public repository URL or upload a ZIP without connecting GitHub."
            action={
              <button
                className="button button-dark"
                onClick={onConnect}
                disabled={isConnecting}
              >
                <Github size={15} />
                {isConnecting ? "Connecting…" : "Connect GitHub"}
              </button>
            }
          />
        </section>
      )}
      {connected && isLoading && (
        <section className="panel">
          <div className="repository-loading" role="status">Loading repositories from GitHub…</div>
        </section>
      )}
      {connected && !isLoading && githubRepositories.length === 0 && (
        <section className="panel">
          <EmptyState
            icon={Boxes}
            title="No repositories found"
            description="GitHub returned no repositories available to the connected account."
          />
        </section>
      )}
      {githubRepositories.length > 0 && (
        <RepositoryList
          title="GitHub repositories"
          repositories={githubRepositories}
        />
      )}
      {importedRepositories.length > 0 && (
        <RepositoryList
          title="Imported codebases"
          repositories={importedRepositories}
        />
      )}
    </>
  );
}
