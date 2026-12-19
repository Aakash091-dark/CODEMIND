"use client";

import { Boxes } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";
import type { ViewId } from "@/types/view";

export function Dashboard({
  go,
  connected
}: {
  go: (view: ViewId) => void;
  connected: boolean;
}) {
  return (
    <>
      <PageHeading
        eyebrow="WORKSPACE"
        title="Overview"
        description={connected
          ? "Repository insights will appear here as CODEMIND adds analysis for your connected repositories."
          : "Connect GitHub to load the repositories available to your account."}
      />
      <section className="panel">
        <EmptyState
          icon={Boxes}
          title={connected ? "No repository data available" : "GitHub is not connected"}
          description={connected
            ? "No repository insights are available yet. View the repositories returned by GitHub."
            : "Connect GitHub to view your authorized repositories and start using CODEMIND."}
          action={
            <button
              className="button button-outline"
              onClick={() => go("repositories")}
            >
              View repositories
            </button>
          }
        />
      </section>
    </>
  );
}
