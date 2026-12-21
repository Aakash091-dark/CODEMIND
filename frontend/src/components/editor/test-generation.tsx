"use client";

import { useEffect, useState, type FormEvent } from "react";
import { Code2, LoaderCircle, Play, Send } from "lucide-react";
import { ChatThread, type ChatEntry } from "@/components/intelligence/chat-thread";
import {
  RepositoryPicker,
  repositoryKey
} from "@/components/intelligence/repository-picker";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";
import {
  generateRepositoryTests,
  getRepositorySymbols,
  runGeneratedTests,
  type RepositorySymbol,
  type TestRunResponse
} from "@/lib/intelligence";
import type { Repository } from "@/stores/repository-store";
import type { ViewId } from "@/types/view";

function symbolKey(symbol: RepositorySymbol): string {
  return `${symbol.path}:${symbol.name}`;
}

export function Tests({
  repositories,
  isLoadingRepositories,
  repositoriesError,
  go
}: {
  repositories: Repository[];
  isLoadingRepositories: boolean;
  repositoriesError: string;
  go: (view: ViewId) => void;
}) {
  const [selectedKey, setSelectedKey] = useState("");
  const [symbols, setSymbols] = useState<RepositorySymbol[]>([]);
  const [selectedSymbolKey, setSelectedSymbolKey] = useState("");
  const [instructions, setInstructions] = useState("");
  const [testCode, setTestCode] = useState("");
  const [messages, setMessages] = useState<ChatEntry[]>([]);
  const [runResult, setRunResult] = useState<TestRunResponse | null>(null);
  const [isLoadingSymbols, setIsLoadingSymbols] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState("");
  const selectedRepository =
    repositories.find((repository) => repositoryKey(repository) === selectedKey) ??
    repositories[0] ??
    null;
  const selectedSymbol =
    symbols.find((symbol) => symbolKey(symbol) === selectedSymbolKey) ??
    symbols[0] ??
    null;

  useEffect(() => {
    if (repositories.length > 0 && !repositories.some(
      (repository) => repositoryKey(repository) === selectedKey
    )) {
      setSelectedKey(repositoryKey(repositories[0]));
    }
  }, [repositories, selectedKey]);

  useEffect(() => {
    if (!selectedRepository) {
      setSymbols([]);
      setSelectedSymbolKey("");
      return;
    }
    let active = true;
    setIsLoadingSymbols(true);
    setError("");
    setSymbols([]);
    setSelectedSymbolKey("");
    setTestCode("");
    setRunResult(null);
    setMessages([]);
    getRepositorySymbols(selectedRepository)
      .then((response) => {
        if (!active) return;
        setSymbols(response.symbols);
        if (response.symbols.length === 0) {
          setError(
            "No Python classes or functions were found in this repository."
          );
        }
      })
      .catch((symbolsError: unknown) => {
        if (!active) return;
        setError(
          symbolsError instanceof Error
            ? symbolsError.message
            : "Unable to inspect this repository."
        );
      })
      .finally(() => {
        if (active) setIsLoadingSymbols(false);
      });
    return () => {
      active = false;
    };
  }, [selectedRepository?.id, selectedRepository?.source_type]);

  function changeRepository(value: string) {
    setSelectedKey(value);
    setSymbols([]);
    setSelectedSymbolKey("");
    setTestCode("");
    setRunResult(null);
    setMessages([]);
    setError("");
  }

  async function handleGenerate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const request = instructions.trim();
    if (!selectedRepository || !selectedSymbol || !request || isGenerating) return;
    setMessages((current) => [
      ...current,
      {
        role: "user",
        content: `Generate pytest tests for ${selectedSymbol.name}: ${request}`
      }
    ]);
    setIsGenerating(true);
    setError("");
    setRunResult(null);
    try {
      const generated = await generateRepositoryTests(
        selectedRepository,
        selectedSymbol,
        request
      );
      setTestCode(generated.test_code);
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: `Draft tests for ${generated.source_path} · ${generated.source_symbol}`,
          code: generated.test_code,
          model: generated.model
        }
      ]);
    } catch (generationError) {
      setError(
        generationError instanceof Error
          ? generationError.message
          : "Unable to generate test drafts."
      );
    } finally {
      setIsGenerating(false);
    }
  }

  async function handleRunTests() {
    if (!selectedRepository || !testCode.trim() || isRunning) return;
    setIsRunning(true);
    setError("");
    setRunResult(null);
    try {
      setRunResult(await runGeneratedTests(selectedRepository, testCode));
    } catch (runError) {
      setError(
        runError instanceof Error
          ? runError.message
          : "Unable to run tests in the isolated sandbox."
      );
    } finally {
      setIsRunning(false);
    }
  }

  return (
    <>
      <PageHeading
        eyebrow="CODE INTELLIGENCE"
        title="Test generation"
        description="Choose a repository and function, generate a pytest draft, then review and run it in an isolated Docker sandbox."
      />
      {repositoriesError && (
        <p className="auth-error intelligence-error" role="alert">
          {repositoriesError}
        </p>
      )}
      {isLoadingRepositories && repositories.length === 0 ? (
        <section className="panel">
          <div className="repository-loading" role="status">
            Loading your repositories…
          </div>
        </section>
      ) : repositories.length === 0 ? (
        <section className="panel">
          <EmptyState
            icon={Code2}
            title="No repositories available"
            description="Connect GitHub or import a repository before generating tests."
            action={
              <button
                className="button button-dark"
                onClick={() => go("repositories")}
              >
                Choose a repository
              </button>
            }
          />
        </section>
      ) : (
        <div className="intelligence-workspace">
          <section className="panel intelligence-control-panel test-generation-controls">
            <RepositoryPicker
              repositories={repositories}
              value={selectedRepository ? repositoryKey(selectedRepository) : ""}
              onChange={changeRepository}
              disabled={isLoadingSymbols || isGenerating || isRunning}
            />
            <label className="intelligence-symbol-picker">
              <span>Python function or class</span>
              <select
                value={selectedSymbol ? symbolKey(selectedSymbol) : ""}
                onChange={(event) => {
                  setSelectedSymbolKey(event.target.value);
                  setTestCode("");
                  setRunResult(null);
                }}
                disabled={isLoadingSymbols || symbols.length === 0 || isGenerating || isRunning}
              >
                {symbols.length === 0 ? (
                  <option value="">
                    {isLoadingSymbols ? "Loading source symbols…" : "No symbols found"}
                  </option>
                ) : (
                  symbols.map((symbol) => (
                    <option key={symbolKey(symbol)} value={symbolKey(symbol)}>
                      {symbol.kind} {symbol.name} · {symbol.path}:{symbol.start_line}
                    </option>
                  ))
                )}
              </select>
            </label>
          </section>

          {error && <p className="auth-error intelligence-error" role="alert">{error}</p>}

          <section className="panel intelligence-chat-panel">
            <div className="intelligence-section-heading">
              <div>
                <h2>Generate tests with CODEMIND</h2>
                <p>
                  {selectedRepository?.full_name}
                  {selectedSymbol
                    ? ` · ${selectedSymbol.path}:${selectedSymbol.start_line}`
                    : ""}
                </p>
              </div>
              {isGenerating && (
                <span className="intelligence-thinking">Generating…</span>
              )}
            </div>
            <ChatThread
              messages={messages}
              emptyTitle="Describe the tests you need"
              emptyDescription="CODEMIND will inspect the selected source and draft tests. The draft is not run until you review it and choose Run tests."
            />
            <form
              className="intelligence-composer"
              onSubmit={handleGenerate}
            >
              <textarea
                value={instructions}
                onChange={(event) => setInstructions(event.target.value)}
                placeholder="For example: cover valid inputs, edge cases, and expected errors…"
                aria-label="Test generation instructions"
                maxLength={8000}
                rows={2}
                disabled={!selectedSymbol || isGenerating || isRunning}
                required
              />
              <button
                className="button button-dark"
                type="submit"
                disabled={!instructions.trim() || !selectedSymbol || isGenerating || isRunning}
                aria-label="Generate tests"
              >
                {isGenerating ? (
                  <LoaderCircle className="spin" size={15} />
                ) : (
                  <Send size={15} />
                )}
              </button>
            </form>
            <p className="intelligence-model-note">
              Tests are drafts generated by your configured local Ollama model. Review before running.
            </p>
          </section>

          {testCode && (
            <section className="panel generated-tests-panel">
              <div className="intelligence-section-heading">
                <div>
                  <h2>Generated test draft</h2>
                  <p>Review or edit the test source before execution.</p>
                </div>
                <button
                  className="button button-dark"
                  onClick={() => void handleRunTests()}
                  disabled={isRunning || isGenerating}
                >
                  {isRunning ? (
                    <LoaderCircle className="spin" size={14} />
                  ) : (
                    <Play size={14} />
                  )}
                  {isRunning ? "Running in Docker…" : "Run tests"}
                </button>
              </div>
              <textarea
                className="generated-test-editor"
                value={testCode}
                onChange={(event) => {
                  setTestCode(event.target.value);
                  setRunResult(null);
                }}
                aria-label="Generated pytest code"
                spellCheck={false}
                rows={16}
              />
              {runResult && (
                <div className={`test-run-result ${runResult.passed ? "passed" : "failed"}`}>
                  <div className="test-run-result-heading">
                    <strong>{runResult.passed ? "Tests passed" : "Tests failed"}</strong>
                    <span>
                      {runResult.coverage_percent === null
                        ? "Coverage unavailable"
                        : `${runResult.coverage_percent.toFixed(1)}% coverage`}
                    </span>
                  </div>
                  <pre>{runResult.output || "The test runner returned no output."}</pre>
                </div>
              )}
            </section>
          )}
        </div>
      )}
    </>
  );
}
