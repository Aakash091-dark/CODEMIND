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
  id: number;
  name: string;
  full_name: string;
  private: boolean;
  html_url: string;
  description: string | null;
  language: string | null;
  default_branch: string;
  updated_at: string;
  pushed_at: string | null;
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
