"use client";
import { ArrowRight, ArrowUpRight, Bell, Boxes, ChevronDown, ChevronRight, CircleHelp, Code2, Command, ExternalLink, GitBranch, GitPullRequest, LayoutDashboard, LifeBuoy, MoreHorizontal, Search, Settings2, ShieldCheck, Sparkles, Terminal, TrendingUp, X } from "lucide-react";
import { useMemo, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Logo } from "@/components/ui/workspace-primitives";
import { Dashboard } from "@/components/dashboard/overview";
import { Architecture } from "@/components/dashboard/architecture";
import { Analytics } from "@/components/dashboard/analytics";
import { Repositories } from "@/components/repository/repositories";
import { Assistant } from "@/components/assistant/assistant";
import { Analysis } from "@/components/analysis/code-analysis";
import { Dependencies } from "@/components/graph/dependency-graph";
import { Tests } from "@/components/editor/test-generation";
import { Reviews } from "@/components/reviews/pull-request-reviews";
import { Settings } from "@/components/layout/settings";
import { useRepositories, type Repository } from "@/stores/repository-store";
import type { ViewId } from "@/types/view";

const navGroups = [
  {
    label: "WORKSPACE",
    items: [
      { id: "overview" as const, label: "Overview", icon: LayoutDashboard },
      { id: "repositories" as const, label: "Repositories", icon: Boxes, badge: "4" },
      { id: "assistant" as const, label: "AI assistant", icon: Sparkles, badge: "NEW" }
    ]
  },
  {
    label: "CODE INTELLIGENCE",
    items: [
      { id: "analysis" as const, label: "Code analysis", icon: ShieldCheck, badge: "12" },
      { id: "dependencies" as const, label: "Dependencies", icon: GitBranch },
      { id: "tests" as const, label: "Test generation", icon: Terminal },
      { id: "reviews" as const, label: "Pull requests", icon: GitPullRequest, badge: "3" }
    ]
  },
  {
    label: "INSIGHTS",
    items: [
      { id: "architecture" as const, label: "Architecture", icon: Boxes },
      { id: "analytics" as const, label: "Analytics", icon: TrendingUp },
      { id: "settings" as const, label: "Settings", icon: Settings2 }
    ]
  }
];

const viewPaths: Record<ViewId, string> = {
  overview: "/dashboard",
  repositories: "/repositories",
  assistant: "/assistant",
  analysis: "/analysis",
  dependencies: "/dependencies",
  tests: "/tests",
  reviews: "/reviews",
  architecture: "/architecture",
  analytics: "/analytics",
  settings: "/settings"
};

const pathViews: Record<string, ViewId> = {
  "/dashboard": "overview",
  "/repositories": "repositories",
  "/assistant": "assistant",
  "/analysis": "analysis",
  "/dependencies": "dependencies",
  "/tests": "tests",
  "/reviews": "reviews",
  "/architecture": "architecture",
  "/analytics": "analytics",
  "/settings": "settings"
};

const pageTitles: Record<ViewId, string> = {
  overview: "Overview",
  repositories: "Repositories",
  assistant: "AI assistant",
  analysis: "Code analysis",
  dependencies: "Dependency graph",
  tests: "Test generation",
  reviews: "Pull request reviews",
  architecture: "Architecture",
  analytics: "Analytics",
  settings: "Settings"
};

export default function Workspace({ initialView }: { initialView: ViewId }) {
  const router = useRouter();
  const pathname = usePathname();
  const { repositories, setRepositories } = useRepositories();
  const activeView = pathViews[pathname] ?? initialView;
  const [search, setSearch] = useState("");
  const [mobileNav, setMobileNav] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const searchResults = useMemo(() => repositories.filter((repo) => `${repo.owner}/${repo.name}`.toLowerCase().includes(search.toLowerCase())), [repositories, search]);
  function go(view: ViewId) {
    setMobileNav(false);
    setSettingsOpen(false);
    router.push(viewPaths[view]);
  }
  function renderContent() {
    switch (activeView) {
      case "repositories": return <Repositories repositories={repositories} setRepositories={setRepositories} onOpen={() => go("assistant")} />;
      case "assistant": return <Assistant />;
      case "analysis": return <Analysis />;
      case "dependencies": return <Dependencies />;
      case "tests": return <Tests />;
      case "reviews": return <Reviews />;
      case "architecture": return <Architecture />;
      case "analytics": return <Analytics />;
      case "settings": return <Settings />;
      default: return <Dashboard repositories={repositories} go={go} />;
    }
  }
  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileNav ? "mobile-open" : ""}`}>
        <div className="sidebar-top"><Logo /><button className="mobile-close icon-button" onClick={() => setMobileNav(false)} aria-label="Close navigation"><X size={18} /></button></div>
        <button className="workspace-switch"><div className="workspace-avatar">A</div><span><strong>Acme Engineering</strong><small>Free plan</small></span><ChevronDown size={15} /></button>
        <nav className="main-nav" aria-label="Main navigation">
          {navGroups.map((group) => <div className="nav-group" key={group.label}><span className="nav-label">{group.label}</span>{group.items.map((item) => { const Icon = item.icon; return <button key={item.id} className={`nav-item ${activeView === item.id ? "active" : ""}`} onClick={() => go(item.id)}><Icon size={17} strokeWidth={1.8} /><span>{item.label}</span>{"badge" in item && item.badge && <small className={`nav-badge ${item.badge === "NEW" ? "new" : ""}`}>{item.badge}</small>}</button>; })}</div>)}
        </nav>
        <div className="sidebar-bottom"><div className="usage-card"><div className="usage-top"><span>Monthly usage</span><span>68%</span></div><div className="usage-progress"><i /></div><p>2,740 / 4,000 files indexed</p><button>Upgrade plan <ArrowRight size={13} /></button></div><button className="nav-item support-link"><CircleHelp size={17} /><span>Help & support</span><ExternalLink size={13} /></button><button className="profile-button" onClick={() => setSettingsOpen(!settingsOpen)}><div className="profile-avatar">AC</div><span><strong>Alex Carter</strong><small>alex@acme.dev</small></span><MoreHorizontal size={17} /></button>{settingsOpen && <div className="profile-popover"><button onClick={() => go("settings")}>Account settings <Settings2 size={14} /></button><button onClick={() => go("overview")}>Workspace overview <ArrowRight size={14} /></button></div>}</div>
      </aside>
      {mobileNav && <button className="mobile-scrim" onClick={() => setMobileNav(false)} aria-label="Close navigation" />}
      <main className="main-area">
        <header className="topbar"><div className="breadcrumbs"><button className="mobile-menu icon-button" onClick={() => setMobileNav(true)} aria-label="Open navigation"><Command size={17} /></button><span>Workspace</span><ChevronRight size={14} /><strong>{pageTitles[activeView]}</strong></div><div className="topbar-actions"><span className="demo-mode-chip">DEMO MODE</span><label className="global-search"><Search size={15} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search anything..." /><kbd>⌘ K</kbd>{search && <div className="search-popover">{searchResults.length ? searchResults.map((repo) => <button key={repo.name} onClick={() => { go("repositories"); setSearch(""); }}><div className="repo-avatar"><Code2 size={14} /></div><span><strong>{repo.name}</strong><small>{repo.owner}/{repo.name}</small></span><ArrowUpRight size={14} /></button>) : <span className="search-empty">No repositories found</span>}</div>}</label><button className="icon-button notification-button" aria-label="Notifications"><Bell size={17} /><i /></button><div className="topbar-divider" /><button className="topbar-avatar" aria-label="Open profile">AC</button></div></header>
        <div className="content-area">{renderContent()}<footer className="app-footer"><span>© 2026 CODEMIND</span><span><span className="footer-status" /> Demo data · integrations not connected</span><button><LifeBuoy size={13} /> Help center</button></footer></div>
      </main>
    </div>
  );
}
