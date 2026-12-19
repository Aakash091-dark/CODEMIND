"use client";

import { ShieldAlert } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Analysis() {
  return (
    <>
      <PageHeading
        eyebrow="CODE INTELLIGENCE"
        title="Code analysis"
        description="Analysis findings are shown here when a connected repository has been scanned."
      />
      <section className="panel">
        <EmptyState
          icon={ShieldAlert}
          title="No analysis results"
          description="There are no scan results to show. Connect and analyze a repository to see verified findings here."
        />
      </section>
    </>
  );
}
