"use client";
import { Activity, ArrowRight, ArrowUpRight, Boxes, CheckCircle2, ChevronDown, FileCode2, GitCommitHorizontal, GitPullRequest, MoreHorizontal, Plus, ShieldAlert, ShieldCheck } from "lucide-react";
import type { Repository } from "@/stores/repository-store";
import type { ViewId } from "@/types/view";
import { PageHeading, StatCard, HealthChart, RepoTable } from "@/components/ui/workspace-primitives";

export function Dashboard({ repositories, go }: { repositories: Repository[]; go: (view: ViewId) => void }) {
  return (
    <>
      <PageHeading eyebrow="WORKSPACE OVERVIEW" title="Good morning, Alex" description="Here’s what’s happening across your codebase." action={<button className="button button-dark" onClick={() => go("repositories")}><Plus size={16} /> Add repository</button>} />
      <div className="stats-grid">
        <StatCard label="Repositories" value="04" change="+1" detail="this month" icon={Boxes} tone="blue" />
        <StatCard label="Files indexed" value="2,740" change="+128" detail="this week" icon={FileCode2} tone="violet" />
        <StatCard label="Code health" value="87.4" change="+2.8%" detail="vs last month" icon={Activity} tone="green" />
        <StatCard label="Open issues" value="24" change="−12%" detail="vs last month" icon={ShieldAlert} tone="orange" />
      </div>
      <div className="dashboard-grid">
        <section className="panel health-panel">
          <div className="panel-heading"><div><h2>Code health</h2><p>Quality score across all repositories</p></div><button className="select-button">Last 30 days <ChevronDown size={14} /></button></div>
          <div className="chart-summary"><strong>87.4</strong><span className="trend"><ArrowUpRight size={14} /> 2.8%</span><span className="summary-caption">vs previous period</span></div>
          <HealthChart />
        </section>
        <section className="panel issue-panel">
          <div className="panel-heading"><div><h2>Issues by severity</h2><p>Across all repositories</p></div><button className="icon-button" aria-label="More options"><MoreHorizontal size={18} /></button></div>
          <div className="issue-total"><strong>24</strong><span>open issues</span></div>
          <div className="severity-stack"><span className="sev-critical" /><span className="sev-high" /><span className="sev-medium" /><span className="sev-low" /></div>
          <div className="severity-list">
            {[["Critical", "2", "critical"], ["High", "6", "high"], ["Medium", "9", "medium"], ["Low", "7", "low"]].map(([label, count, level]) => <div className="severity-item" key={label}><span className={`severity-dot ${level}`} />{label}<strong>{count}</strong></div>)}
          </div>
          <button className="text-link" onClick={() => go("analysis")}>View all issues <ArrowRight size={14} /></button>
        </section>
      </div>
      <div className="dashboard-grid lower-grid">
        <section className="panel repos-panel">
          <div className="panel-heading"><div><h2>Your repositories</h2><p>Recently indexed projects</p></div><button className="text-link" onClick={() => go("repositories")}>View all <ArrowRight size={14} /></button></div>
          <RepoTable repositories={repositories.slice(0, 4)} onOpen={() => go("repositories")} />
        </section>
        <section className="panel activity-panel">
          <div className="panel-heading"><div><h2>Recent activity</h2><p>Latest updates from your workspace</p></div><button className="icon-button" aria-label="More options"><MoreHorizontal size={18} /></button></div>
          <div className="activity-list">
            {activityItems.map((item, index) => {
              const Icon = item.icon;
              return <div className="activity-item" key={item.title}><div className={`activity-icon ${item.tone}`}><Icon size={15} /></div><div className="activity-copy"><strong>{item.title}</strong><span>{item.meta}</span></div><time>{item.time}</time>{index < activityItems.length - 1 && <i className="activity-line" />}</div>;
            })}
          </div>
        </section>
      </div>
      <div className="bottom-note"><ShieldCheck size={15} /><span>Your code stays private. CODEMIND never trains on your source code.</span><button>Learn about security <ArrowRight size={13} /></button></div>
    </>
  );
}

const activityItems = [
  { icon: ShieldAlert, tone: "red", title: "SQL injection risk detected", meta: "platform-api · src/db/queries.py", time: "12 min ago" },
  { icon: GitPullRequest, tone: "violet", title: "PR #248 review completed", meta: "web-dashboard · by Olivia Chen", time: "48 min ago" },
  { icon: GitCommitHorizontal, tone: "blue", title: "Repository indexed", meta: "event-worker · 14 files updated", time: "2 hrs ago" },
  { icon: CheckCircle2, tone: "green", title: "Security scan passed", meta: "design-system · no critical issues", time: "Yesterday" }
];
