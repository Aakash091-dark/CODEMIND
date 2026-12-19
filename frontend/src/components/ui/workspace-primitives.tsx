"use client";
import { Activity, ArrowUpRight, Code2, MoreHorizontal } from "lucide-react";
import type { Repository } from "@/stores/repository-store";

export function Logo() {
  return (
    <div className="brand-lockup">
      <div className="brand-mark"><span /><span /><span /><span /></div>
      <span className="brand-name">code<span>mind</span></span>
      <span className="brand-beta">BETA</span>
    </div>
  );
}

export function PageHeading({ eyebrow, title, description, action }: { eyebrow?: string; title: string; description?: string; action?: React.ReactNode }) {
  return (
    <div className="page-heading">
      <div>
        {eyebrow && <div className="eyebrow">{eyebrow}</div>}
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {action && <div className="heading-action">{action}</div>}
    </div>
  );
}

export function StatCard({ label, value, change, icon: Icon, tone, detail }: { label: string; value: string; change: string; icon: typeof Activity; tone: string; detail: string }) {
  return (
    <article className="stat-card">
      <div className="stat-top">
        <span className="stat-label">{label}</span>
        <span className={`stat-icon ${tone}`}><Icon size={17} /></span>
      </div>
      <div className="stat-value">{value}</div>
      <div className="stat-foot"><span className="trend"><ArrowUpRight size={13} /> {change}</span><span>{detail}</span></div>
    </article>
  );
}

export function HealthChart() {
  const bars = [40, 54, 46, 62, 51, 72, 59, 67, 55, 81, 69, 76, 63, 88, 74, 82, 71, 94, 78, 86, 73, 100, 84, 92];
  return (
    <div className="chart-area">
      <div className="chart-y-labels"><span>100</span><span>75</span><span>50</span><span>25</span></div>
      <div className="chart-main">
        <div className="chart-grid"><i /><i /><i /><i /></div>
        <div className="chart-bars">{bars.map((height, index) => <span key={index} style={{ height: `${height}%` }} className={index > 19 ? "bar recent" : "bar"} />)}</div>
        <div className="chart-x-labels"><span>May 01</span><span>May 08</span><span>May 15</span><span>May 22</span><span>May 29</span></div>
      </div>
    </div>
  );
}

export function RepoTable({ repositories, onOpen }: { repositories: Repository[]; onOpen: () => void }) {
  return (
    <div className="table-scroll">
      <table className="data-table">
        <thead><tr><th>REPOSITORY</th><th>LANGUAGE</th><th>FILES</th><th>HEALTH SCORE</th><th>LAST INDEXED</th><th /></tr></thead>
        <tbody>
          {repositories.map((repo) => (
            <tr key={`${repo.owner}/${repo.name}`} onClick={onOpen} className="clickable-row">
              <td><div className="repo-cell"><div className="repo-avatar"><Code2 size={16} /></div><div><strong>{repo.name}</strong><span>{repo.owner}/{repo.name}</span></div></div></td>
              <td><span className={`language-dot ${repo.color}`} />{repo.language}</td>
              <td>{repo.files}</td>
              <td><div className="health-cell"><div className="mini-progress"><i style={{ width: `${repo.health}%` }} /></div><span>{repo.health}</span></div></td>
              <td className="muted-cell">{repo.updated}</td>
              <td><button className="icon-button table-more" aria-label={`More options for ${repo.name}`}><MoreHorizontal size={17} /></button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
