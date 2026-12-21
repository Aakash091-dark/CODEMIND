"use client";

import {
  createContext,
  useContext,
  useState,
  type Dispatch,
  type ReactNode,
  type SetStateAction
} from "react";

export type Repository = {
  id: number | string;
  name: string;
  full_name: string;
  owner: string | null;
  source_type: "github" | "public_url" | "zip";
  private: boolean | null;
  html_url: string | null;
  description: string | null;
  language: string | null;
  default_branch: string | null;
  branch_count: number | null;
  created_at: string | null;
  updated_at: string;
  pushed_at: string | null;
  file_count: number | null;
};

type RepositoryContextValue = {
  repositories: Repository[];
  setRepositories: Dispatch<SetStateAction<Repository[]>>;
};

const RepositoryContext = createContext<RepositoryContextValue | null>(null);

export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const [repositories, setRepositories] = useState<Repository[]>([]);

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
