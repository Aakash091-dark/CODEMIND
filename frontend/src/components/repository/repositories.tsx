"use client";
import { Boxes, ChevronLeft, ChevronRight, Clock3, FileCode2, Filter, Github, LockKeyhole, Plus, Search, X } from "lucide-react";
import { useState } from "react";
import type { FormEvent } from "react";
import type { Repository } from "@/stores/repository-store";
import { PageHeading, RepoTable } from "@/components/ui/workspace-primitives";

export function Repositories({ repositories, setRepositories, onOpen }: { repositories: Repository[]; setRepositories: (repos: Repository[]) => void; onOpen: () => void }) {
  const [dialogOpen, setDialogOpen] = useState(false);
  const [repoUrl, setRepoUrl] = useState("");
  const [filter, setFilter] = useState("");
  const [notice, setNotice] = useState("");
  const filtered = repositories.filter((repo) => `${repo.owner}/${repo.name} ${repo.language}`.toLowerCase().includes(filter.toLowerCase()));
  function addRepo(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const input = repoUrl.trim();
    const match = input.match(/^https:\/\/github\.com\/([^/?#]+)\/([^/?#]+)\/?$/i)
      ?? input.match(/^github\.com\/([^/?#]+)\/([^/?#]+)\/?$/i)
      ?? input.match(/^([^/\s?#]+)\/([^/\s?#]+)$/);
    if (!match) {
      setNotice("Enter a GitHub repository URL or owner/repository.");
      return;
    }
    const [, owner, rawName] = match;
    const name = rawName.replace(/\.git$/i, "");
    if (!/^[\w.-]+$/.test(owner) || !/^[\w.-]+$/.test(name)) {
      setNotice("Enter a GitHub repository URL or owner/repository.");
      return;
    }
    if (repositories.some((repo) => repo.owner.toLowerCase() === owner.toLowerCase() && repo.name.toLowerCase() === name.toLowerCase())) {
      setNotice("That repository is already in your workspace.");
      return;
    }
    setRepositories([{ name, owner, language: "Detecting…", color: "unknown", files: "—", health: 0, status: "Indexing", updated: "Just now" }, ...repositories]);
    setDialogOpen(false);
    setRepoUrl("");
    setNotice("");
  }
  return (
    <>
      <PageHeading eyebrow="WORKSPACE" title="Repositories" description="Connect and understand every codebase in your workspace." action={<button className="button button-dark" onClick={() => { setDialogOpen(true); setNotice(""); }}><Plus size={16} /> Connect repository</button>} />
      <div className="repo-overview">
        <div className="repo-overview-card"><div className="repo-overview-icon blue"><Boxes size={18} /></div><span>Connected repositories</span><strong>{String(repositories.length).padStart(2, "0")}</strong><small>Across your workspace</small></div>
        <div className="repo-overview-card"><div className="repo-overview-icon violet"><FileCode2 size={18} /></div><span>Files indexed</span><strong>2,740</strong><small>Across all branches</small></div>
        <div className="repo-overview-card"><div className="repo-overview-icon green"><Clock3 size={18} /></div><span>Last sync</span><strong className="sync-value">12 min ago</strong><small>All repositories up to date</small></div>
      </div>
      <section className="panel repos-page-panel">
        <div className="panel-heading repo-toolbar"><div><h2>All repositories <span className="count-pill">{repositories.length}</span></h2><p>Monitor indexing and code health</p></div><div className="table-actions"><label className="table-search"><Search size={15} /><input value={filter} onChange={(event) => setFilter(event.target.value)} placeholder="Search repositories" /></label><button className="select-button"><Filter size={14} /> Filters</button></div></div>
        {notice && <div className="inline-notice">{notice}</div>}
        <RepoTable repositories={filtered} onOpen={onOpen} />
        <div className="table-footer"><span>Showing {filtered.length} of {repositories.length} repositories</span><div><button className="pagination-button" disabled><ChevronLeft size={15} /></button><button className="pagination-button active">1</button><button className="pagination-button" disabled><ChevronRight size={15} /></button></div></div>
      </section>
      {dialogOpen && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setDialogOpen(false); }}><form className="modal-card" onSubmit={addRepo}><button type="button" className="modal-close icon-button" onClick={() => setDialogOpen(false)} aria-label="Close"><X size={18} /></button><div className="modal-icon"><Github size={22} /></div><h2>Connect a repository</h2><p>Demo mode: adding a repository updates this preview only. GitHub authorization and indexing are not connected yet.</p><label className="field-label" htmlFor="repo-url">Repository URL</label><input id="repo-url" className="text-input" value={repoUrl} onChange={(event) => setRepoUrl(event.target.value)} placeholder="github.com/acme/platform-api" autoFocus />{notice && <span className="field-error">{notice}</span>}<div className="modal-footnote"><LockKeyhole size={14} /> No source code is uploaded in this preview</div><button className="button button-dark modal-submit" type="submit"><Github size={16} /> Add to preview</button></form></div>}
    </>
  );
}
