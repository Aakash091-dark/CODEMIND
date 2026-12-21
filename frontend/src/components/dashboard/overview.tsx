"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  ArrowRight,
  FileArchive,
  Github,
  Link2,
  LoaderCircle,
  Upload
} from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";
import { RepositoryTable } from "@/components/repository/repository-table";
import {
  importPublicRepository,
  uploadRepositoryZip,
  type ImportedRepository,
  type RepositoryImportResponse
} from "@/lib/repositories";
import type { Repository } from "@/stores/repository-store";
import type { ViewId } from "@/types/view";

type DashboardProps = {
  go: (view: ViewId) => void;
  connected: boolean;
  oauthConfigured: boolean;
  repositories: Repository[];
  isLoadingRepositories: boolean;
  repositoriesError: string;
  connectionNotice: string;
  isConnecting: boolean;
  connectionError: string;
  onConnect: () => void;
  onImported: (repository: ImportedRepository) => void;
};

function importSummary(result: RepositoryImportResponse): string {
  const imported = `${result.files_imported} text file${result.files_imported === 1 ? "" : "s"} imported`;
  return result.files_skipped
    ? `${imported}; ${result.files_skipped} unsupported or oversized file${result.files_skipped === 1 ? " was" : "s were"} skipped.`
    : `${imported}.`;
}

export function Dashboard({
  go,
  connected,
  oauthConfigured,
  repositories,
  isLoadingRepositories,
  repositoriesError,
  connectionNotice,
  isConnecting,
  connectionError,
  onConnect,
  onImported
}: DashboardProps) {
  const [showUrlForm, setShowUrlForm] = useState(false);
  const [showImportOptions, setShowImportOptions] = useState(false);
  const [repositoryUrl, setRepositoryUrl] = useState("");
  const [busy, setBusy] = useState<"url" | "zip" | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const fileInput = useRef<HTMLInputElement>(null);
  const importSection = useRef<HTMLElement | null>(null);
  const githubRepositories = repositories.filter(
    (repository) => repository.source_type === "github"
  );
  const importedRepositories = repositories.filter(
    (repository) => repository.source_type !== "github"
  );
  const privateRepositories = githubRepositories.filter(
    (repository) => repository.private === true
  );
  const publicRepositories = githubRepositories.filter(
    (repository) => repository.private === false
  );

  useEffect(() => {
    if (showImportOptions && showUrlForm) {
      importSection.current?.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    }
  }, [showImportOptions, showUrlForm]);

  async function handleUrlImport(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy("url");
    setError("");
    setNotice("");
    try {
      const result = await importPublicRepository(repositoryUrl);
      onImported(result.repository);
      setNotice(`${result.repository.full_name}: ${importSummary(result)}`);
      setRepositoryUrl("");
    } catch (importError) {
      setError(
        importError instanceof Error
          ? importError.message
          : "Unable to import this repository."
      );
    } finally {
      setBusy(null);
    }
  }

  async function handleZipSelection(file: File | undefined) {
    if (!file) return;
    setError("");
    setNotice("");
    if (!file.name.toLowerCase().endsWith(".zip")) {
      setError("Choose a ZIP archive.");
      return;
    }
    if (file.size > 25 * 1024 * 1024) {
      setError("ZIP files must be 25 MB or smaller.");
      return;
    }

    setBusy("zip");
    try {
      const result = await uploadRepositoryZip(file);
      onImported(result.repository);
      setNotice(`${result.repository.full_name}: ${importSummary(result)}`);
      if (fileInput.current) fileInput.current.value = "";
    } catch (importError) {
      setError(
        importError instanceof Error
          ? importError.message
          : "Unable to import this ZIP archive."
      );
    } finally {
      setBusy(null);
    }
  }

  return (
    <>
      <input
        ref={fileInput}
        className="visually-hidden"
        type="file"
        accept=".zip,application/zip"
        aria-label="Choose a repository ZIP archive"
        onChange={(event) => void handleZipSelection(event.target.files?.[0])}
      />
      <PageHeading
        eyebrow="WORKSPACE"
        title="Overview"
        description={repositories.length > 0
          ? "Your connected repositories and imported codebases."
          : "Connect a repository to give CODEMIND a codebase to work with."}
      />
      {repositoriesError && (
        <p className="auth-error dashboard-repository-error" role="alert">
          {repositoriesError}
        </p>
      )}
      {connectionNotice && (
        <p className="github-notice dashboard-repository-notice" role="status">
          {connectionNotice}
        </p>
      )}
      {isLoadingRepositories && repositories.length === 0 ? (
        <section className="panel">
          <div className="repository-loading" role="status">
            Loading your repositories…
          </div>
        </section>
      ) : repositories.length > 0 ? (
        <>
          <section className="repository-overview-stats" aria-label="Repository summary">
            <article className="repository-overview-stat">
              <span>Total repositories</span>
              <strong>{repositories.length}</strong>
              <small>GitHub and imported codebases</small>
            </article>
            <article className="repository-overview-stat">
              <span>Private repositories</span>
              <strong>{privateRepositories.length}</strong>
              <small>From your connected GitHub account</small>
            </article>
            <article className="repository-overview-stat">
              <span>Public repositories</span>
              <strong>{publicRepositories.length}</strong>
              <small>From your connected GitHub account</small>
            </article>
            <article className="repository-overview-stat">
              <span>Imported codebases</span>
              <strong>{importedRepositories.length}</strong>
              <small>Public URL or ZIP upload</small>
            </article>
          </section>

          <section className="panel repository-overview-panel">
            <div className="repository-list-heading">
              <div>
                <h2>Repositories</h2>
                <small>
                  {githubRepositories.length} GitHub · {importedRepositories.length} imported
                </small>
              </div>
              <div className="repository-overview-actions">
                <button
                  className="button button-outline"
                  onClick={() => {
                    setShowImportOptions(true);
                    setShowUrlForm(true);
                    setError("");
                    setNotice("");
                  }}
                  disabled={busy !== null}
                >
                  <Link2 size={13} />
                  Public URL
                </button>
                <button
                  className="button button-dark"
                  onClick={() => fileInput.current?.click()}
                  disabled={busy !== null}
                >
                  <FileArchive size={13} />
                  Upload ZIP
                </button>
              </div>
            </div>
            <RepositoryTable repositories={repositories} />
          </section>
        </>
      ) : (
        <section className="panel dashboard-connect-empty">
          <EmptyState
            icon={Github}
            title={connected ? "No repositories found" : "Connect your codebase"}
            description={connected
              ? "GitHub did not return repositories for this account. You can import a public repository URL or upload a ZIP instead."
              : "Connect GitHub, paste a public repository URL, or upload a ZIP archive to get started."}
          />
        </section>
      )}
      {(repositories.length === 0 || showImportOptions) && (
      <section className="connect-repository-section" ref={importSection}>
        <div className="connect-repository-heading">
          <div>
            <h2>{repositories.length > 0 ? "Add another repository" : "Connect a repository"}</h2>
            <p>Choose how you want CODEMIND to access your codebase.</p>
          </div>
          <button
            className="button button-outline"
            onClick={() => go("repositories")}
          >
            View repositories <ArrowRight size={14} />
          </button>
        </div>

        {(connectionError || error) && (
          <p className="auth-error" role="alert">
            {connectionError || error}
          </p>
        )}
        {notice && <p className="github-notice" role="status">{notice}</p>}

        <div className="connect-options-grid">
          <article className="connect-option-card recommended">
            <span className="connect-option-badge">Recommended</span>
            <div className="connect-option-icon github"><Github size={20} /></div>
            <h3>Connect GitHub</h3>
            <p>Authorize GitHub and select public or private repositories.</p>
            <button
              className="button button-dark connect-option-action"
              onClick={onConnect}
              disabled={isConnecting || busy !== null}
            >
              <Github size={15} />
              {isConnecting
                ? "Connecting…"
                : connected
                  ? "Reconnect GitHub"
                  : oauthConfigured
                    ? "Connect GitHub"
                    : "Set up GitHub App"}
            </button>
            {!oauthConfigured && (
              <small className="connect-option-hint">
                One-time setup in Settings. No personal access token needed.
              </small>
            )}
          </article>

          <article className="connect-option-card">
            <div className="connect-option-icon url"><Link2 size={20} /></div>
            <h3>Paste repository URL</h3>
            <p>Quickly import a public repository from GitHub.</p>
            {!showUrlForm ? (
              <button
                className="button button-outline connect-option-action"
                onClick={() => {
                  setShowUrlForm(true);
                  setError("");
                  setNotice("");
                }}
                disabled={busy !== null}
              >
                Enter repository URL
              </button>
            ) : (
              <form className="repository-url-form" onSubmit={handleUrlImport}>
                <label htmlFor="repository-url">GitHub repository URL</label>
                <input
                  id="repository-url"
                  type="url"
                  placeholder="https://github.com/owner/repository"
                  value={repositoryUrl}
                  onChange={(event) => setRepositoryUrl(event.target.value)}
                  required
                  maxLength={2048}
                  disabled={busy !== null}
                />
                <div>
                  <button
                    className="button button-dark"
                    type="submit"
                    disabled={busy !== null || !repositoryUrl.trim()}
                  >
                    {busy === "url" && <LoaderCircle className="spin" size={14} />}
                    {busy === "url" ? "Importing…" : "Import repository"}
                  </button>
                  <button
                    className="button button-outline"
                    type="button"
                    onClick={() => {
                      setShowUrlForm(false);
                      if (repositories.length > 0) setShowImportOptions(false);
                    }}
                    disabled={busy !== null}
                  >
                    Cancel
                  </button>
                </div>
              </form>
            )}
          </article>

          <article className="connect-option-card">
            <div className="connect-option-icon upload"><FileArchive size={20} /></div>
            <h3>Upload ZIP</h3>
            <p>Import a local or private codebase without connecting GitHub.</p>
            <button
              className="button button-outline connect-option-action"
              onClick={() => fileInput.current?.click()}
              disabled={busy !== null}
            >
              {busy === "zip" ? (
                <LoaderCircle className="spin" size={14} />
              ) : (
                <Upload size={15} />
              )}
              {busy === "zip" ? "Uploading…" : "Choose ZIP file"}
            </button>
            <small className="connect-option-hint">Maximum file size: 25 MB</small>
          </article>
        </div>
      </section>
      )}
    </>
  );
}
