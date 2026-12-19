"use client";

import { GitBranch } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Dependencies() {
  return (
    <>
      <PageHeading
        eyebrow="CODE INTELLIGENCE"
        title="Dependency graph"
        description="Explore relationships discovered in your indexed repositories."
      />
      <section className="panel">
        <EmptyState
          icon={GitBranch}
          title="No dependency data"
          description="Dependency relationships will appear after a repository has been connected and indexed."
        />
      </section>
    </>
  );
}
