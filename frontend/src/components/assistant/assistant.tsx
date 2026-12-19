"use client";

import { Sparkles } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Assistant() {
  return (
    <>
      <PageHeading
        eyebrow="CODE INTELLIGENCE"
        title="AI code assistant"
        description="Ask questions grounded in your connected source code."
      />
      <section className="panel">
        <EmptyState
          icon={Sparkles}
          title="Assistant is waiting for repository data"
          description="Connect and index a repository before asking questions about its code."
        />
      </section>
    </>
  );
}
