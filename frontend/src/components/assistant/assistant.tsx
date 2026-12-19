"use client";
import { ArrowRight, ArrowUpRight, ChevronDown, Clock3, Code2, Command, ExternalLink, FileCode2, GitBranch, MoreHorizontal, Plus, Send, ShieldCheck, Sparkles } from "lucide-react";
import { useState } from "react";
import { PageHeading } from "@/components/ui/workspace-primitives";

export function Assistant() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<{ role: "user" | "assistant"; text: string }[]>([]);
  const prompts = ["How does authentication work?", "Find the main API entry points", "What should I test before a deploy?"];
  function send(text: string) {
    const value = text.trim();
    if (!value) return;
    setMessages((current) => [...current, { role: "user", text: value }, { role: "assistant", text: "Authentication is handled by the API middleware, which validates the bearer token before requests reach protected routes. The token is decoded by the auth service and the resulting user identity is attached to the request context. I found the route definitions and token validation code in the indexed snapshot." }]);
    setQuestion("");
  }
  return (
    <>
      <PageHeading eyebrow="CODE INTELLIGENCE" title="AI code assistant" description="Ask questions about your codebase and get answers grounded in source." action={<button className="select-button"><span className="green-status-dot" /> platform-api <ChevronDown size={14} /></button>} />
      <div className="assistant-layout">
        <section className="panel chat-panel">
          <div className="chat-topline"><div className="repo-context"><div className="repo-avatar"><Code2 size={15} /></div><div><strong>platform-api</strong><span>main · indexed 12 min ago</span></div></div><button className="select-button">New conversation <Plus size={14} /></button></div>
          <div className="chat-scroll">
            {messages.length === 0 ? <div className="chat-welcome"><div className="assistant-orb"><Sparkles size={25} /></div><h2>Your codebase, understood.</h2><p>Ask anything about <strong>platform-api</strong>. Answers include source references you can verify.</p><div className="suggestion-list">{prompts.map((prompt) => <button key={prompt} onClick={() => send(prompt)}>{prompt}<ArrowUpRight size={14} /></button>)}</div></div> : <div className="message-list">{messages.map((message, index) => <div className={`chat-message ${message.role}`} key={`${index}-${message.role}`}><div className="message-avatar">{message.role === "user" ? "AC" : <Sparkles size={15} />}</div><div className="message-body"><span className="message-author">{message.role === "user" ? "Alex Carter" : "CODEMIND"}</span><p>{message.text}</p>{message.role === "assistant" && <button className="citation-card"><FileCode2 size={15} /><span><strong>src/auth/middleware.py</strong><small>Lines 18–42 · Authentication middleware</small></span><ExternalLink size={14} /></button>}</div></div>)}</div>}
          </div>
          <form className="chat-composer" onSubmit={(event) => { event.preventDefault(); send(question); }}><textarea value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); send(question); } }} placeholder="Ask a question about your codebase…" rows={2} /><div className="composer-footer"><span><Command size={13} /> Enter to send · Shift + Enter for new line</span><button type="submit" className="send-button" disabled={!question.trim()} aria-label="Send message"><Send size={16} /></button></div></form>
        </section>
        <aside className="assistant-side"><section className="panel context-panel"><div className="panel-heading"><div><h2>Repository context</h2><p>Sources available to the assistant</p></div><button className="icon-button" aria-label="More options"><MoreHorizontal size={18} /></button></div><div className="context-stat"><div><span>Indexed files</span><strong>1,284</strong></div><FileCode2 size={17} /></div><div className="context-stat"><div><span>Code symbols</span><strong>3,806</strong></div><Code2 size={17} /></div><div className="context-stat"><div><span>Last indexed</span><strong>12 min ago</strong></div><Clock3 size={17} /></div><div className="context-divider" /><div className="context-label">CONNECTED BRANCH</div><div className="branch-context"><GitBranch size={15} /> main <span className="branch-sha">a8c21f9</span></div></section><section className="panel privacy-card"><div className="privacy-icon"><ShieldCheck size={17} /></div><strong>Your code stays yours</strong><p>Answers are grounded in your repository. Your source is never used to train AI models.</p><button className="text-link">Learn about privacy <ArrowRight size={13} /></button></section></aside>
      </div>
    </>
  );
}
