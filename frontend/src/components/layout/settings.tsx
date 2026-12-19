"use client";

import { Github } from "lucide-react";
import type { AuthUser } from "@/lib/auth";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Settings({ user }: { user: AuthUser }) {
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
          <EmptyState
            icon={Github}
            title="No integrations connected"
            description="Connected source-control and notification integrations will be listed here when configured."
          />
        </section>
      </div>
    </>
  );
}
