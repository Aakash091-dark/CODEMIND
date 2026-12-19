"use client";

import { Github } from "lucide-react";
import type { AuthUser } from "@/lib/auth";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

type SettingsProps = {
  user: AuthUser;
  connectionError: string;
  connectionNotice: string;
  isConnecting: boolean;
  onConnect: () => void;
};

export function Settings({
  user,
  connectionError,
  connectionNotice,
  isConnecting,
  onConnect
}: SettingsProps) {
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
          <div className="settings-section">
            <h2>Integrations</h2>
            <p>Connect GitHub to view repositories available to your account.</p>
            {connectionNotice && (
              <p className="github-notice" role="status">{connectionNotice}</p>
            )}
            {connectionError && (
              <p className="auth-error" role="alert">{connectionError}</p>
            )}
            {user.github_connected ? (
              <div className="github-account">
                <span className="github-connected"><Github size={14} /> Connected</span>
                <strong>{user.github_login ? `@${user.github_login}` : "GitHub account"}</strong>
                {user.github_connected_at && (
                  <small>
                    Connected {new Date(user.github_connected_at).toLocaleDateString()}
                  </small>
                )}
                <button
                  className="button button-outline"
                  onClick={onConnect}
                  disabled={isConnecting}
                >
                  <Github size={14} />
                  {isConnecting ? "Connecting…" : "Reconnect GitHub"}
                </button>
              </div>
            ) : (
              <EmptyState
                icon={Github}
                title="GitHub is not connected"
                description="Connect your GitHub account to load your authorized repositories."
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
            )}
          </div>
        </section>
      </div>
    </>
  );
}
