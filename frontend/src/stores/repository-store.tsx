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
  id: string;
  name: string;
  owner: string;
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
