"use client";

import { createContext, useContext, useState, type Dispatch, type ReactNode, type SetStateAction } from "react";

export type Repository = {
  name: string;
  owner: string;
  language: string;
  color: string;
  files: string;
  health: number;
  status: "Indexed" | "Indexing";
  updated: string;
};

const demoRepositories: Repository[] = [
  { name: "platform-api", owner: "acme", language: "Python", color: "python", files: "1,284", health: 92, status: "Indexed", updated: "12 min ago" },
  { name: "web-dashboard", owner: "acme", language: "TypeScript", color: "typescript", files: "846", health: 86, status: "Indexed", updated: "1 hr ago" },
  { name: "event-worker", owner: "acme", language: "Python", color: "python", files: "392", health: 78, status: "Indexed", updated: "3 hrs ago" },
  { name: "design-system", owner: "acme", language: "TypeScript", color: "typescript", files: "218", health: 95, status: "Indexed", updated: "Yesterday" }
];

type RepositoryContextValue = {
  repositories: Repository[];
  setRepositories: Dispatch<SetStateAction<Repository[]>>;
};

const RepositoryContext = createContext<RepositoryContextValue | null>(null);

export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const [repositories, setRepositories] = useState(demoRepositories);

  return (
    <RepositoryContext.Provider value={{ repositories, setRepositories }}>
      {children}
    </RepositoryContext.Provider>
  );
}

export function useRepositories() {
  const context = useContext(RepositoryContext);
  if (!context) {
    throw new Error("useRepositories must be used within a WorkspaceProvider.");
  }
  return context;
}
