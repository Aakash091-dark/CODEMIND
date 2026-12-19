"use client";

import { Boxes } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";
import type { ViewId } from "@/types/view";

export function Dashboard({ go }: { go: (view: ViewId) => void }) {
  return (
    <>
      <PageHeading
        eyebrow="WORKSPACE"
        title="Overview"
        description="Repository insights will appear here when your workspace has connected data."
      />
      <section className="panel">
        <EmptyState
          icon={Boxes}
          title="No repositories connected"
          description="Connect a source repository to see code analysis, activity, and engineering insights here."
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
