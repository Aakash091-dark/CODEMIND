"use client";

import {
  ArrowRight,
  Boxes,
  ChevronRight,
  CircleHelp,
  Code2,
  Command,
  GitBranch,
  GitPullRequest,
  LayoutDashboard,
  Search,
  Settings2,
  ShieldCheck,
  Sparkles,
  Terminal,
  TrendingUp,
  X
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Analysis } from "@/components/analysis/code-analysis";
import { Assistant } from "@/components/assistant/assistant";
import { Analytics } from "@/components/dashboard/analytics";
import { Architecture } from "@/components/dashboard/architecture";
import { Dashboard } from "@/components/dashboard/overview";
import { Dependencies } from "@/components/graph/dependency-graph";
import { Settings } from "@/components/layout/settings";
import { Repositories } from "@/components/repository/repositories";
import { Reviews } from "@/components/reviews/pull-request-reviews";
import { Tests } from "@/components/editor/test-generation";
import { Logo, EmptyState } from "@/components/ui/workspace-primitives";
import { ApiError, clearAccessToken } from "@/lib/api";
import { getCurrentUser, type AuthUser } from "@/lib/auth";
import {
  beginGitHubConnection,
  getGitHubConfiguration,
  getGitHubRepositories,
  saveGitHubConfiguration
} from "@/lib/github";
import {
  getImportedRepositories,
  toWorkspaceRepository,
  type ImportedRepository
} from "@/lib/repositories";
import type { Repository } from "@/stores/repository-store";
import { useRepositories } from "@/stores/repository-store";
import type { ViewId } from "@/types/view";

const navGroups = [
  {
    label: "WORKSPACE",
    items: [
      { id: "overview" as const, label: "Overview", icon: LayoutDashboard },
      { id: "repositories" as const, label: "Repositories", icon: Boxes },
      { id: "assistant" as const, label: "AI assistant", icon: Sparkles }
    ]
  },
  {
    label: "CODE INTELLIGENCE",
    items: [
      { id: "analysis" as const, label: "Code analysis", icon: ShieldCheck },
      { id: "dependencies" as const, label: "Dependencies", icon: GitBranch },
      { id: "tests" as const, label: "Test generation", icon: Terminal },
      { id: "reviews" as const, label: "Pull requests", icon: GitPullRequest }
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

const pathViews: Record<string, ViewId> = Object.fromEntries(
  Object.entries(viewPaths).map(([view, path]) => [path, view])
) as Record<string, ViewId>;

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

function initials(user: AuthUser): string {
  const parts = user.display_name.trim().split(/\s+/);
  if (parts.length > 1) {
    return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase();
  }
  return user.display_name.slice(0, 2).toUpperCase();
}

export default function Workspace({ initialView }: { initialView: ViewId }) {
  const router = useRouter();
  const pathname = usePathname();
  const { repositories, setRepositories } = useRepositories();
  const activeView = pathViews[pathname] ?? initialView;
  const [user, setUser] = useState<AuthUser | null>(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [authError, setAuthError] = useState("");
  const [search, setSearch] = useState("");
  const [mobileNav, setMobileNav] = useState(false);
  const [githubLoading, setGithubLoading] = useState(true);
  const [githubError, setGithubError] = useState("");
  const [githubConnectionError, setGithubConnectionError] = useState("");
  const [githubNotice, setGithubNotice] = useState("");
  const [githubConnecting, setGithubConnecting] = useState(false);
  const [githubOAuthConfigured, setGithubOAuthConfigured] = useState(false);
  const [githubConfigurationLoading, setGithubConfigurationLoading] = useState(true);
  const [githubConfigurationSaving, setGithubConfigurationSaving] = useState(false);
  const [githubRedirectUri, setGithubRedirectUri] = useState("");
  const [githubHomepageUrl, setGithubHomepageUrl] = useState("");

  const searchResults = useMemo(
    () =>
      repositories.filter((repo) =>
        repo.full_name.toLowerCase().includes(search.toLowerCase())
      ),
    [repositories, search]
  );

  useEffect(() => {
    let active = true;
    getCurrentUser()
      .then(({ user: currentUser }) => {
        if (active) setUser(currentUser);
      })
      .catch((error: unknown) => {
        if (!active) return;
        if (error instanceof ApiError && error.status === 401) {
          clearAccessToken();
          router.replace("/login");
          return;
        }
        setAuthError(
          error instanceof Error
            ? error.message
            : "Unable to load your account. Please try again."
        );
      })
      .finally(() => {
        if (active) setAuthLoading(false);
      });
    return () => {
      active = false;
    };
  }, [router]);

  useEffect(() => {
    if (!user) return;
    let active = true;
    setGithubConfigurationLoading(true);
    getGitHubConfiguration()
      .then((configuration) => {
        if (!active) return;
        setGithubOAuthConfigured(configuration.configured);
        setGithubRedirectUri(configuration.redirect_uri);
        setGithubHomepageUrl(configuration.homepage_url);
      })
      .catch((error: unknown) => {
        if (active) {
          setGithubConnectionError(
            error instanceof Error
              ? error.message
              : "Unable to check GitHub setup."
          );
        }
      })
      .finally(() => {
        if (active) setGithubConfigurationLoading(false);
      });
    return () => {
      active = false;
    };
  }, [user]);

  useEffect(() => {
    const url = new URL(window.location.href);
    const connectionStatus = url.searchParams.get("github");
    if (!connectionStatus) return;

    if (connectionStatus === "connected") {
      setGithubNotice("GitHub connected successfully.");
    } else {
      const notices: Record<string, string> = {
        cancelled: "GitHub connection was cancelled.",
        invalid_callback: "GitHub returned an incomplete authorization response.",
        invalid_state: "The GitHub authorization expired or was invalid. Please try again.",
        expired_state: "The GitHub authorization expired. Please try again.",
        connection_failed: "GitHub authorization failed. Check your OAuth App Client ID, Client Secret, and callback URL in Settings, then try again.",
        account_unavailable: "Your CODEMIND account is unavailable. Please sign in again.",
        not_configured: "GitHub connection could not be completed. Check your OAuth App details in Settings and try again.",
        configuration_required: "Your GitHub OAuth App setup is missing. Add your app details in Settings and connect again."
      };
      setGithubConnectionError(
        notices[connectionStatus] ?? "GitHub connection could not be completed."
      );
    }

    url.searchParams.delete("github");
    window.history.replaceState(window.history.state, "", url.toString());
  }, []);

  useEffect(() => {
    if (!user) return;
    let active = true;
    setGithubLoading(true);
    setGithubError("");
    const githubRequest: Promise<Repository[]> = user.github_connected
      ? getGitHubRepositories().then((response) =>
          response.repositories.map((repository) => ({
            ...repository,
            source_type: "github" as const,
            file_count: null
          }))
        )
      : Promise.resolve([]);
    Promise.all([
      githubRequest.catch((error: unknown) => {
        if (active) {
          setGithubError(
            error instanceof Error
              ? error.message
              : "Unable to load repositories from GitHub."
          );
        }
        return [];
      }),
      getImportedRepositories()
        .then((response) =>
          response.repositories.map(toWorkspaceRepository)
        )
        .catch((error: unknown) => {
          if (active) {
            setGithubError((current) =>
              [
                current,
                error instanceof Error
                  ? error.message
                  : "Unable to load imported repositories."
              ]
                .filter(Boolean)
                .join(" ")
            );
          }
          return [];
        })
    ])
      .then(([githubRepositories, importedRepositories]) => {
        if (active) {
          setRepositories([...githubRepositories, ...importedRepositories]);
        }
      })
      .finally(() => {
        if (active) setGithubLoading(false);
      });
    return () => {
      active = false;
    };
  }, [setRepositories, user]);

  function addImportedRepository(imported: ImportedRepository) {
    const repository = toWorkspaceRepository(imported);
    setRepositories((current) => [
      repository,
      ...current.filter(
        (existing) =>
          existing.source_type !== repository.source_type
          || existing.id !== repository.id
      )
    ]);
  }

  async function connectGitHub() {
    setGithubConnectionError("");
    if (!githubOAuthConfigured) {
      go("settings");
      return;
    }
    setGithubConnecting(true);
    try {
      const response = await beginGitHubConnection();
      window.location.assign(response.authorization_url);
    } catch (error) {
      const message = error instanceof Error ? error.message : "";
      setGithubConnectionError(
        error instanceof ApiError && error.status === 409
          ? "Set up your GitHub OAuth App in Settings before connecting."
          : message || "Unable to start GitHub authorization. Please try again."
      );
      setGithubConnecting(false);
    }
  }

  async function saveGitHubOAuthConfiguration(
    clientId: string,
    clientSecret: string
  ) {
    setGithubConfigurationSaving(true);
    setGithubConnectionError("");
    try {
      const configuration = await saveGitHubConfiguration(clientId, clientSecret);
      setGithubOAuthConfigured(configuration.configured);
      setGithubRedirectUri(configuration.redirect_uri);
      setGithubHomepageUrl(configuration.homepage_url);
      setUser((currentUser) =>
        currentUser
          ? {
              ...currentUser,
              github_connected: false,
              github_login: null,
              github_connected_at: null
            }
          : currentUser
      );
      setRepositories((currentRepositories) =>
        currentRepositories.filter(
          (repository) => repository.source_type !== "github"
        )
      );
    } finally {
      setGithubConfigurationSaving(false);
    }
  }

  function go(view: ViewId) {
    setMobileNav(false);
    router.push(viewPaths[view]);
  }

  function renderContent() {
    if (!user) return null;
    switch (activeView) {
      case "repositories":
        return (
          <Repositories
            connected={user.github_connected}
            repositories={repositories}
            isLoading={githubLoading}
            error={githubError}
            connectionError={githubConnectionError}
            isConnecting={githubConnecting}
            onConnect={connectGitHub}
          />
        );
      case "assistant":
        return <Assistant />;
      case "analysis":
        return (
          <Analysis
            repositories={repositories}
            isLoadingRepositories={githubLoading}
            repositoriesError={githubError}
            go={go}
          />
        );
      case "dependencies":
        return <Dependencies />;
      case "tests":
        return (
          <Tests
            repositories={repositories}
            isLoadingRepositories={githubLoading}
            repositoriesError={githubError}
            go={go}
          />
        );
      case "reviews":
        return <Reviews />;
      case "architecture":
        return <Architecture />;
      case "analytics":
        return <Analytics />;
      case "settings":
        return (
          <Settings
            user={user}
            connectionError={githubConnectionError}
            connectionNotice={githubNotice}
            githubOAuthConfigured={githubOAuthConfigured}
            githubConfigurationLoading={githubConfigurationLoading}
            githubHomepageUrl={githubHomepageUrl}
            githubRedirectUri={githubRedirectUri}
            isConnecting={githubConnecting}
            isSavingGitHubConfiguration={githubConfigurationSaving}
            onConnect={connectGitHub}
            onSaveGitHubConfiguration={saveGitHubOAuthConfiguration}
            onViewImportOptions={() => go("overview")}
          />
        );
      default:
        return (
          <Dashboard
            go={go}
            connected={user.github_connected}
            oauthConfigured={githubOAuthConfigured}
            repositories={repositories}
            isLoadingRepositories={githubLoading}
            repositoriesError={githubError}
            connectionNotice={githubNotice}
            isConnecting={githubConnecting}
            connectionError={githubConnectionError}
            onConnect={connectGitHub}
            onImported={addImportedRepository}
          />
        );
    }
  }

  if (authLoading) {
    return (
      <main className="workspace-gate" aria-live="polite">
        Loading your account…
      </main>
    );
  }

  if (authError) {
    return (
      <main className="workspace-gate">
        <EmptyState
          title="Account data is unavailable"
          description={authError}
          action={
            <button
              className="button button-outline"
              onClick={() => window.location.reload()}
            >
              Try again
            </button>
          }
        />
      </main>
    );
  }

  if (!user) return null;

  const userInitials = initials(user);

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileNav ? "mobile-open" : ""}`}>
        <div className="sidebar-top">
          <Logo />
          <button
            className="mobile-close icon-button"
            onClick={() => setMobileNav(false)}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>
        <nav className="main-nav" aria-label="Main navigation">
          {navGroups.map((group) => (
            <div className="nav-group" key={group.label}>
              <span className="nav-label">{group.label}</span>
              {group.items.map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.id}
                    className={`nav-item ${activeView === item.id ? "active" : ""}`}
                    onClick={() => go(item.id)}
                  >
                    <Icon size={17} strokeWidth={1.8} />
                    <span>{item.label}</span>
                  </button>
                );
              })}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <button
            className="nav-item support-link"
            onClick={() => go("settings")}
          >
            <CircleHelp size={17} />
            <span>Account and integrations</span>
            <ArrowRight size={13} />
          </button>
          <button
            className="profile-button"
            onClick={() => go("settings")}
            aria-label="Open account settings"
          >
            <div className="profile-avatar">{userInitials}</div>
            <span>
              <strong>{user.display_name}</strong>
              <small>{user.email}</small>
            </span>
            <Settings2 size={17} />
          </button>
        </div>
      </aside>
      {mobileNav && (
        <button
          className="mobile-scrim"
          onClick={() => setMobileNav(false)}
          aria-label="Close navigation"
        />
      )}
      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs">
            <button
              className="mobile-menu icon-button"
              onClick={() => setMobileNav(true)}
              aria-label="Open navigation"
            >
              <Command size={17} />
            </button>
            <span>Workspace</span>
            <ChevronRight size={14} />
            <strong>{pageTitles[activeView]}</strong>
          </div>
          <div className="topbar-actions">
            <label className="global-search">
              <Search size={15} />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search repositories"
                aria-label="Search repositories"
              />
              <kbd>⌘ K</kbd>
              {search && (
                <div className="search-popover">
                  {searchResults.length ? (
                    searchResults.map((repo) => (
                      <button
                        key={repo.id}
                        onClick={() => {
                          go("repositories");
                          setSearch("");
                        }}
                      >
                        <div className="repo-avatar">
                          <Code2 size={14} />
                        </div>
                        <span>
                          <strong>{repo.name}</strong>
                          <small>{repo.full_name}</small>
                        </span>
                      </button>
                    ))
                  ) : (
                    <span className="search-empty">
                      No matching repository data
                    </span>
                  )}
                </div>
              )}
            </label>
            <div className="topbar-divider" />
            <button
              className="topbar-avatar"
              aria-label={`Account: ${user.display_name}`}
              onClick={() => go("settings")}
            >
              {userInitials}
            </button>
          </div>
        </header>
        <div className="content-area">
          {renderContent()}
          <footer className="app-footer">
            <span>© 2026 CODEMIND</span>
            <span>
              {repositories.length === 0
                ? user.github_connected
                  ? githubLoading
                    ? "Loading GitHub repositories"
                    : "No repositories returned by GitHub"
                  : "Connect GitHub to view repositories"
                : `${repositories.length} connected repositories`}
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}
