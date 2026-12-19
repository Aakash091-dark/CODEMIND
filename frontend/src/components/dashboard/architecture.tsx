"use client";

import { Boxes } from "lucide-react";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Architecture() {
  return (
    <>
      <PageHeading
        eyebrow="INSIGHTS"
        title="Architecture"
        description="Explore system structure and connections discovered from your source code."
      />
      <section className="panel">
        <EmptyState
          icon={Boxes}
          title="No architecture data"
          description="Connect and index a repository before viewing its services, modules, and integrations."
        />
      </section>
    </>
  );
}
