"use client";

import { Code2 } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Tests() {
  return (
    <>
      <PageHeading
        eyebrow="CODE INTELLIGENCE"
        title="Test generation"
        description="Review generated test drafts based on source from your repositories."
      />
      <section className="panel">
        <EmptyState
          icon={Code2}
          title="No source files available"
          description="Connect and index a repository before generating tests from its code."
        />
      </section>
    </>
  );
}
