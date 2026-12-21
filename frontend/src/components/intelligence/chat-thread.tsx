"use client";

import type { RepositoryCitation } from "@/lib/intelligence";

export type ChatEntry = {
  role: "user" | "assistant";
  content: string;
  model?: string;
  citations?: RepositoryCitation[];
  code?: string;
};

export function ChatThread({
  messages,
  emptyTitle,
  emptyDescription
}: {
  messages: ChatEntry[];
  emptyTitle: string;
  emptyDescription: string;
}) {
  if (messages.length === 0) {
    return (
      <div className="intelligence-chat-empty">
        <strong>{emptyTitle}</strong>
        <p>{emptyDescription}</p>
      </div>
    );
  }

  return (
    <div className="intelligence-chat-thread" aria-live="polite">
      {messages.map((message, index) => (
        <article
          className={`intelligence-chat-message ${message.role}`}
          key={`${message.role}-${index}`}
        >
          <div className="intelligence-chat-message-label">
            {message.role === "user" ? "You" : "CODEMIND"}
            {message.model && <span>{message.model}</span>}
          </div>
          {message.code ? (
            <pre className="intelligence-code-output"><code>{message.code}</code></pre>
          ) : (
            <p>{message.content}</p>
          )}
          {message.citations && message.citations.length > 0 && (
            <div className="intelligence-citations">
              <span>Repository sources</span>
              {message.citations.map((citation) => (
                <span key={`${citation.path}:${citation.start_line}`}>
                  {citation.path}:{citation.start_line}
                  {citation.end_line > citation.start_line
                    ? `–${citation.end_line}`
                    : ""}
                </span>
              ))}
            </div>
          )}
        </article>
      ))}
    </div>
  );
}
