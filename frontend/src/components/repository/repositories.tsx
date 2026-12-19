"use client";

import { Boxes, ExternalLink, Github, LockKeyhole } from "lucide-react";
import type { Repository } from "@/stores/repository-store";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

type RepositoriesProps = {
  connected: boolean;
  repositories: Repository[];
  isLoading: boolean;
  error: string;
  connectionError: string;
  isConnecting: boolean;
  onConnect: () => void;
};

export function Repositories({
  connected,
  repositories,
  isLoading,
  error,
  connectionError,
  isConnecting,
  onConnect
}: RepositoriesProps) {
  return (
    <>
      <PageHeading
        eyebrow="WORKSPACE"
        title="Repositories"
        description="Repositories available to the GitHub account you connected."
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
      {!connected ? (
        <section className="panel">
          <EmptyState
            icon={Github}
            title="Connect GitHub to view repositories"
            description="Authorize CODEMIND to list the repositories available to your GitHub account."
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
      ) : isLoading ? (
        <section className="panel">
          <div className="repository-loading" role="status">Loading repositories from GitHub…</div>
        </section>
      ) : repositories.length === 0 ? (
        <section className="panel">
          <EmptyState
            icon={Boxes}
            title="No repositories found"
            description="GitHub returned no repositories available to the connected account."
          />
        </section>
      ) : (
        <section className="panel">
          <div className="repository-list-heading">
            <h2>Authorized repositories</h2>
            <span>{repositories.length}</span>
          </div>
          <ul className="repository-list">
            {repositories.map((repository) => (
              <li key={repository.id}>
                <div className="repository-list-main">
                  <a href={repository.html_url} target="_blank" rel="noreferrer">
                    <strong>{repository.full_name}</strong>
                    <ExternalLink size={13} />
                  </a>
                  {repository.description && <p>{repository.description}</p>}
                  <span>
                    {repository.language ?? "Language not detected"}
                    {" · "}
                    Updated {new Date(repository.updated_at).toLocaleDateString()}
                  </span>
                </div>
                <span className="repository-visibility">
                  {repository.private ? <LockKeyhole size={13} /> : null}
                  {repository.private ? "Private" : "Public"}
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
