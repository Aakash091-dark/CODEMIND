"use client";

import { Activity } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Analytics() {
  return (
    <>
      <PageHeading
        eyebrow="INSIGHTS"
        title="Engineering analytics"
        description="Metrics will be calculated from activity in your connected repositories."
      />
      <section className="panel">
        <EmptyState
          icon={Activity}
          title="No analytics data"
          description="There is no repository activity to report yet. Connect a repository to see metrics based on its actual data."
        />
      </section>
    </>
  );
}
