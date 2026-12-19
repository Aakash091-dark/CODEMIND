"use client";

import { GitPullRequest } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Reviews() {
  return (
    <>
      <PageHeading
        eyebrow="CODE INTELLIGENCE"
        title="Pull request reviews"
        description="Review pull requests from a connected source-control provider."
      />
      <section className="panel">
        <EmptyState
          icon={GitPullRequest}
          title="No pull requests available"
          description="No source-control integration is connected, so there are no pull requests to review."
        />
      </section>
    </>
  );
}
