"use client";

import { useState, type FormEvent } from "react";
import { ArrowUpRight, Check, Copy, Github } from "lucide-react";
import type { AuthUser } from "@/lib/auth";
import { PageHeading } from "@/components/ui/workspace-primitives";

type SettingsProps = {
  user: AuthUser;
  connectionError: string;
  connectionNotice: string;
  githubOAuthConfigured: boolean;
  githubConfigurationLoading: boolean;
  githubHomepageUrl: string;
  githubRedirectUri: string;
  isConnecting: boolean;
  isSavingGitHubConfiguration: boolean;
  onConnect: () => void;
  onSaveGitHubConfiguration: (
    clientId: string,
    clientSecret: string
  ) => Promise<void>;
  onViewImportOptions: () => void;
};

export function Settings({
  user,
  connectionError,
  connectionNotice,
  githubOAuthConfigured,
  githubConfigurationLoading,
  githubHomepageUrl,
  githubRedirectUri,
  isConnecting,
  isSavingGitHubConfiguration,
  onConnect,
  onSaveGitHubConfiguration,
  onViewImportOptions
}: SettingsProps) {
  const [clientId, setClientId] = useState("");
  const [clientSecret, setClientSecret] = useState("");
  const [isEditingCredentials, setIsEditingCredentials] = useState(false);
  const [credentialError, setCredentialError] = useState("");
  const [credentialNotice, setCredentialNotice] = useState("");
  const [copiedValue, setCopiedValue] = useState("");

  async function copyValue(label: string, value: string) {
    try {
      await navigator.clipboard.writeText(value);
      setCopiedValue(label);
    } catch {
      setCredentialError("Could not copy the URL. Select and copy it manually.");
    }
  }

  async function saveCredentials(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setCredentialError("");
    setCredentialNotice("");
    try {
      await onSaveGitHubConfiguration(clientId.trim(), clientSecret);
      setClientId("");
      setClientSecret("");
      setIsEditingCredentials(false);
      setCredentialNotice("GitHub OAuth App saved securely. You can now connect GitHub.");
    } catch (error) {
      setCredentialError(
        error instanceof Error
          ? error.message
          : "Could not save your GitHub OAuth App."
      );
    }
  }

  return (
    <>
      <PageHeading
        eyebrow="ACCOUNT"
        title="Settings"
        description="Account details and connected services."
      />
      <div className="settings-layout">
        <section className="panel settings-panel">
          <div className="settings-section">
            <h2>Account</h2>
            <p>These details are loaded from your CODEMIND account.</p>
            <dl className="account-details">
              <div>
                <dt>Name</dt>
                <dd>{user.display_name}</dd>
              </div>
              <div>
                <dt>Email</dt>
                <dd>{user.email}</dd>
              </div>
              <div>
                <dt>Account ID</dt>
                <dd>{user.id}</dd>
              </div>
            </dl>
          </div>
        </section>
        <section className="panel settings-panel">
          <div className="settings-section github-settings">
            <h2>GitHub</h2>
            <p>Set up your GitHub OAuth App once, then connect your GitHub account.</p>
            {connectionNotice && (
              <p className="github-notice" role="status">{connectionNotice}</p>
            )}
            {connectionError && (
              <p className="auth-error" role="alert">{connectionError}</p>
            )}
            {credentialNotice && (
              <p className="github-notice" role="status">{credentialNotice}</p>
            )}
            {githubConfigurationLoading ? (
              <div className="repository-loading" role="status">
                Checking GitHub setup…
              </div>
            ) : !githubOAuthConfigured || isEditingCredentials ? (
              <div className="github-setup">
                <div className="github-setup-intro">
                  <h3>Create your GitHub OAuth App</h3>
                  <p>
                    These steps happen once for your account. CODEMIND will never
                    ask for your GitHub password or a personal access token.
                  </p>
                  <a
                    href="https://github.com/settings/developers"
                    target="_blank"
                    rel="noreferrer"
                  >
                    Open GitHub Developer Settings <ArrowUpRight size={13} />
                  </a>
                </div>
                <ol className="github-setup-steps">
                  <li>Choose <strong>OAuth Apps</strong>, then <strong>New OAuth App</strong>.</li>
                  <li>Set the homepage URL to the address shown below.</li>
                  <li>Paste this exact callback URL into the app:</li>
                </ol>
                <div className="github-callback-value">
                  <div>
                    <span>Application homepage URL</span>
                    <code>{githubHomepageUrl}</code>
                  </div>
                  <button
                    className="button button-outline"
                    type="button"
                    onClick={() => void copyValue("homepage", githubHomepageUrl)}
                  >
                    {copiedValue === "homepage" ? <Check size={13} /> : <Copy size={13} />}
                    {copiedValue === "homepage" ? "Copied" : "Copy"}
                  </button>
                </div>
                <div className="github-callback-value">
                  <div>
                    <span>Authorization callback URL</span>
                    <code>{githubRedirectUri}</code>
                  </div>
                  <button
                    className="button button-outline"
                    type="button"
                    onClick={() => void copyValue("callback", githubRedirectUri)}
                  >
                    {copiedValue === "callback" ? <Check size={13} /> : <Copy size={13} />}
                    {copiedValue === "callback" ? "Copied" : "Copy"}
                  </button>
                </div>
                <p className="github-setup-note">
                  Create the app, copy its Client ID, and generate a Client Secret.
                  Then enter both below. Your Client Secret is encrypted by the
                  CODEMIND backend and is never sent back to this page.
                </p>
                <form className="github-credentials-form" onSubmit={saveCredentials}>
                  <label htmlFor="github-client-id">OAuth App Client ID</label>
                  <input
                    id="github-client-id"
                    autoComplete="off"
                    maxLength={255}
                    onChange={(event) => setClientId(event.target.value)}
                    required
                    value={clientId}
                  />
                  <label htmlFor="github-client-secret">OAuth App Client Secret</label>
                  <input
                    id="github-client-secret"
                    type="password"
                    autoComplete="new-password"
                    maxLength={512}
                    onChange={(event) => setClientSecret(event.target.value)}
                    required
                    value={clientSecret}
                  />
                  {credentialError && (
                    <p className="auth-error" role="alert">{credentialError}</p>
                  )}
                  <div className="github-setup-actions">
                    <button
                      className="button button-dark"
                      type="submit"
                      disabled={isSavingGitHubConfiguration}
                    >
                      {isSavingGitHubConfiguration ? "Saving securely…" : "Save GitHub App"}
                    </button>
                    {githubOAuthConfigured && (
                      <button
                        className="button button-outline"
                        type="button"
                        onClick={() => {
                          setIsEditingCredentials(false);
                          setClientId("");
                          setClientSecret("");
                          setCredentialError("");
                        }}
                        disabled={isSavingGitHubConfiguration}
                      >
                        Cancel
                      </button>
                    )}
                  </div>
                </form>
              </div>
            ) : (
              <div className="github-account">
                <span className="github-connected">
                  <Github size={14} />
                  {user.github_connected ? "Connected" : "OAuth App ready"}
                </span>
                {user.github_connected ? (
                  <>
                    <strong>{user.github_login ? `@${user.github_login}` : "GitHub account"}</strong>
                    {user.github_connected_at && (
                      <small>
                        Connected {new Date(user.github_connected_at).toLocaleDateString()}
                      </small>
                    )}
                  </>
                ) : (
                  <p>OAuth App credentials are configured for your account.</p>
                )}
                <div className="github-setup-actions">
                  <button
                    className="button button-dark"
                    onClick={onConnect}
                    disabled={isConnecting}
                  >
                    <Github size={14} />
                    {isConnecting
                      ? "Connecting…"
                      : user.github_connected
                        ? "Reconnect GitHub"
                        : "Connect GitHub"}
                  </button>
                  <button
                    className="button button-outline"
                    onClick={() => {
                      setIsEditingCredentials(true);
                      setCredentialError("");
                    }}
                  >
                    Update OAuth App
                  </button>
                </div>
              </div>
            )}
            <div className="github-import-alternative">
              <span>Don’t want to connect GitHub?</span>
              <button
                className="text-link"
                onClick={onViewImportOptions}
              >
                Import a public URL or ZIP instead
              </button>
            </div>
          </div>
        </section>
      </div>
    </>
  );
}
