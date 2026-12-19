"use client";

import { Boxes } from "lucide-react";
import type { Repository } from "@/stores/repository-store";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";

export function Repositories({ repositories }: { repositories: Repository[] }) {
  return (
    <>
      <PageHeading
        eyebrow="WORKSPACE"
        title="Repositories"
        description="Connected source repositories and their indexing status."
      />
      {repositories.length === 0 ? (
        <section className="panel">
          <EmptyState
            icon={Boxes}
            title="No repository data available"
            description="Repository connections are not configured yet. Once connected, your repositories and indexing status will appear here."
          />
        </section>
      ) : (
        <section className="panel">
          <h2 className="panel-title">Connected repositories</h2>
          <ul className="repository-list">
            {repositories.map((repository) => (
              <li key={repository.id}>
                <strong>{repository.name}</strong>
                <span>{repository.owner}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
