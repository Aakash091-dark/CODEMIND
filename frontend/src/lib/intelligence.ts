import { apiRequest } from "@/lib/api";
import type { Repository } from "@/stores/repository-store";

type RepositorySelection = Pick<Repository, "id" | "source_type">;

function selection(repository: RepositorySelection): {
  repository_id: string;
  source_type: Repository["source_type"];
} {
  return {
    repository_id: String(repository.id),
    source_type: repository.source_type
  };
}

export type RepositorySymbol = {
  name: string;
  kind: "class" | "function";
  path: string;
  start_line: number;
  end_line: number;
};

export type RepositorySymbolsResponse = {
  repository_id: string;
  full_name: string;
  symbols: RepositorySymbol[];
  syntax_errors: Array<{
    path: string;
    line: number;
    column: number;
    message: string;
  }>;
  python_files: number;
};

export type AnalysisFinding = {
  tool: string;
  rule_id: string;
  severity: string;
  title: string;
  path: string;
  line: number;
  message: string;
  confidence: string | null;
};

export type AnalysisResponse = {
  repository_id: string;
  full_name: string;
  scope: string;
  files_scanned: number;
  findings: AnalysisFinding[];
  tools: Array<{
    name: string;
    status: "completed" | "unavailable" | "timed_out" | "failed";
    finding_count: number | null;
    message: string | null;
  }>;
  message: string | null;
};

export type RepositoryCitation = {
  path: string;
  start_line: number;
  end_line: number;
};

export type AssistantChatResponse = {
  answer: string;
  model: string;
  citations: RepositoryCitation[];
};

export type TestGenerationResponse = {
  test_code: string;
  model: string;
  source_path: string;
  source_symbol: string;
};

export type TestRunResponse = {
  exit_code: number;
  output: string;
  coverage_percent: number | null;
  passed: boolean;
};

export type RepositoryDependencyGraph = {
  repository_id: string;
  full_name: string;
  nodes: Array<{
    id: string;
    in_degree: number;
    out_degree: number;
  }>;
  edges: Array<{
    source: string;
    target: string;
  }>;
  external_dependencies: string[];
};

export function getRepositorySymbols(repository: RepositorySelection) {
  return apiRequest<RepositorySymbolsResponse>("/api/v1/intelligence/symbols", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(selection(repository))
  });
}

export function runRepositoryAnalysis(repository: RepositorySelection) {
  return apiRequest<AnalysisResponse>("/api/v1/intelligence/analysis", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(selection(repository))
  });
}

export function getRepositoryDependencyGraph(repository: RepositorySelection) {
  return apiRequest<RepositoryDependencyGraph>(
    "/api/v1/intelligence/dependencies",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(selection(repository))
    }
  );
}

export function askRepositoryQuestion(
  repository: RepositorySelection,
  question: string,
  reasoning = false
) {
  return apiRequest<AssistantChatResponse>("/api/v1/intelligence/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...selection(repository),
      question,
      reasoning
    })
  });
}

export function generateRepositoryTests(
  repository: RepositorySelection,
  symbol: RepositorySymbol,
  instructions: string
) {
  return apiRequest<TestGenerationResponse>(
    "/api/v1/intelligence/tests/generate",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...selection(repository),
        path: symbol.path,
        symbol_name: symbol.name,
        instructions
      })
    }
  );
}

export function runGeneratedTests(
  repository: RepositorySelection,
  testCode: string
) {
  return apiRequest<TestRunResponse>("/api/v1/intelligence/tests/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...selection(repository),
      test_code: testCode
    })
  });
}
