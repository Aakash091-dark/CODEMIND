"use client";

import { useEffect, useState, type FormEvent } from "react";
import { LoaderCircle, MessageSquare, Send, ShieldAlert, ShieldCheck, X } from "lucide-react";
import { ChatThread, type ChatEntry } from "@/components/intelligence/chat-thread";
import {
  RepositoryPicker,
  repositoryKey
} from "@/components/intelligence/repository-picker";
import { EmptyState, PageHeading } from "@/components/ui/workspace-primitives";
import {
  askRepositoryQuestion,
  runRepositoryAnalysis,
  type AnalysisResponse
} from "@/lib/intelligence";
import type { Repository } from "@/stores/repository-store";
import type { ViewId } from "@/types/view";

export function Analysis({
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
  const [scan, setScan] = useState<AnalysisResponse | null>(null);
  const [messages, setMessages] = useState<ChatEntry[]>([]);
  const [question, setQuestion] = useState("");
  const [isScanning, setIsScanning] = useState(false);
  const [isChatting, setIsChatting] = useState(false);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [error, setError] = useState("");
  const selectedRepository =
    repositories.find((repository) => repositoryKey(repository) === selectedKey) ??
    repositories[0] ??
    null;

  useEffect(() => {
    if (repositories.length > 0 && !repositories.some(
      (repository) => repositoryKey(repository) === selectedKey
    )) {
      setSelectedKey(repositoryKey(repositories[0]));
      setScan(null);
      setMessages([]);
    }
  }, [repositories, selectedKey]);

  function changeRepository(value: string) {
    setSelectedKey(value);
    setScan(null);
    setMessages([]);
    setError("");
  }

  async function handleScan() {
    if (!selectedRepository) return;
    setIsScanning(true);
    setError("");
    setScan(null);
    try {
      setScan(await runRepositoryAnalysis(selectedRepository));
    } catch (scanError) {
      setError(
        scanError instanceof Error
          ? scanError.message
          : "Unable to analyze this repository."
      );
    } finally {
      setIsScanning(false);
    }
  }

  async function handleQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const prompt = question.trim();
    if (!selectedRepository || !prompt || isChatting) return;
    setMessages((current) => [...current, { role: "user", content: prompt }]);
    setQuestion("");
    setIsChatting(true);
    setError("");
    try {
      const response = await askRepositoryQuestion(selectedRepository, prompt);
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: response.answer,
          model: response.model,
          citations: response.citations
        }
      ]);
    } catch (chatError) {
      setError(
        chatError instanceof Error
          ? chatError.message
          : "Unable to get an answer from the repository assistant."
      );
    } finally {
      setIsChatting(false);
    }
  }

  return (
    <>
      <PageHeading
        eyebrow="CODE INTELLIGENCE"
        title="Code analysis"
        description="Run static checks against a repository, then ask questions grounded in its source."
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
            icon={ShieldAlert}
            title="No repositories available"
            description="Connect GitHub or import a repository before running code analysis."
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
          <section className="panel intelligence-control-panel">
            <RepositoryPicker
              repositories={repositories}
              value={selectedRepository ? repositoryKey(selectedRepository) : ""}
              onChange={changeRepository}
              disabled={isScanning || isChatting}
            />
            <div className="intelligence-actions">
              <button
                className={`button ${isChatOpen ? 'button-outline' : ''}`}
                onClick={() => setIsChatOpen(!isChatOpen)}
              >
                <MessageSquare size={14} />
                {isChatOpen ? "Close chat" : "Ask AI"}
              </button>
              <button
                className="button button-dark"
                onClick={() => void handleScan()}
                disabled={!selectedRepository || isScanning || isChatting}
              >
                {isScanning ? (
                  <LoaderCircle className="spin" size={14} />
                ) : (
                  <ShieldCheck size={14} />
                )}
                {isScanning ? "Analyzing…" : "Run analysis"}
              </button>
            </div>
          </section>

          {error && <p className="auth-error intelligence-error" role="alert">{error}</p>}

          <div className={`intelligence-layout ${isChatOpen ? 'chat-open' : ''}`}>
            <div className="intelligence-main">
              {scan && (
                <section className="panel analysis-results">
                  <div className="intelligence-section-heading">
                    <div>
                      <h2>{scan.full_name}</h2>
                      <p>
                        {scan.files_scanned} Python files scanned ·{" "}
                        {scan.findings.length} findings
                      </p>
                    </div>
                    <span className="analysis-run-badge">Static analysis</span>
                  </div>
                  <div className="analysis-tool-statuses">
                    {scan.tools.map((tool) => (
                      <div className={`analysis-tool-status ${tool.status}`} key={tool.name}>
                        <strong className="capitalize">{tool.name}:</strong>
                        <span>
                          {tool.status === "completed"
                            ? `${tool.finding_count ?? 0} findings`
                            : tool.message ?? tool.status}
                        </span>
                      </div>
                    ))}
                  </div>
                  {scan.message && (
                    <p className="intelligence-inline-note">{scan.message}</p>
                  )}
                  {scan.findings.length === 0 ? (
                    <div className="analysis-no-findings">
                      No findings were reported by the available analyzers.
                    </div>
                  ) : (
                    <div className="table-scroll analysis-findings-scroll">
                      <table className="data-table analysis-table">
                        <thead>
                          <tr>
                            <th>Severity</th>
                            <th>Tool</th>
                            <th>Rule</th>
                            <th>Location</th>
                            <th>Details</th>
                          </tr>
                        </thead>
                        <tbody>
                          {scan.findings.map((finding, index) => (
                            <tr key={`${finding.tool}-${finding.rule_id}-${finding.path}-${finding.line}-${index}`}>
                              <td>
                                <span className={`analysis-severity-badge severity-${finding.severity}`}>
                                  {finding.severity}
                                </span>
                              </td>
                              <td>{finding.tool}</td>
                              <td><code>{finding.rule_id}</code></td>
                              <td className="analysis-location">
                                {finding.path}:{finding.line}
                              </td>
                              <td>
                                <strong>{finding.title}</strong>
                                {finding.message && finding.message !== finding.title && (
                                  <div className="analysis-message">{finding.message}</div>
                                )}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </section>
              )}
            </div>

            {isChatOpen && (
              <aside className="panel intelligence-chat-sidebar">
                <div className="intelligence-section-heading">
                  <div>
                    <h2>Ask about this repository</h2>
                    <p>
                      {selectedRepository?.full_name}
                    </p>
                  </div>
                  <button className="icon-button" onClick={() => setIsChatOpen(false)} aria-label="Close chat">
                    <X size={15} />
                  </button>
                </div>
                {isChatting && <span className="intelligence-thinking">Thinking…</span>}
                <ChatThread
                  messages={messages}
                  emptyTitle="Start a repository conversation"
                  emptyDescription="Ask about code paths, classes, functions, or how a behavior works."
                />
                <form className="intelligence-composer" onSubmit={handleQuestion}>
                  <textarea
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    placeholder="Ask a question about this repository…"
                    aria-label="Ask a question about the selected repository"
                    maxLength={8000}
                    rows={2}
                    disabled={isChatting || isScanning}
                  />
                  <button
                    className="button button-dark"
                    type="submit"
                    disabled={!question.trim() || isChatting || isScanning}
                    aria-label="Send question"
                  >
                    {isChatting ? (
                      <LoaderCircle className="spin" size={15} />
                    ) : (
                      <Send size={15} />
                    )}
                  </button>
                </form>
                <p className="intelligence-model-note">
                  Repository source is retrieved by CODEMIND and processed by your configured local Ollama model.
                </p>
              </aside>
            )}
          </div>
        </div>
      )}
    </>
  );
}
