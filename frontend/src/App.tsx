import { Bot, Briefcase, Code2, FileText, LogOut, Shield, UserCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { AdminDashboard } from "./components/AdminDashboard";
import { AuthPanel } from "./components/AuthPanel";
import { ChatInterface } from "./components/ChatInterface";
import { CodingPanel } from "./components/CodingPanel";
import { DocumentsPanel } from "./components/DocumentsPanel";
import { GovtJobsPanel } from "./components/GovtJobsPanel";
import { api, clearTokens, type UserProfile } from "./services/api";

type TabId = "chat" | "jobs" | "coding" | "documents" | "admin" | "auth";

export function App() {
  const [activeTab, setActiveTab] = useState<TabId>("chat");
  const [user, setUser] = useState<UserProfile | null>(null);

  useEffect(() => {
    if (!localStorage.getItem("pondit_access_token")) return;
    api
      .getMe()
      .then(setUser)
      .catch(() => clearTokens());
  }, []);

  function handleLogout() {
    clearTokens();
    setUser(null);
    setActiveTab("chat");
  }

  return (
    <div className="min-h-screen">
      <a href="#main-content" className="visually-hidden">
        Skip to main content
      </a>

      <header className="border-b border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-900">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-3">
          <div className="flex items-center gap-2.5">
            <Bot className="h-7 w-7 text-blue-600" aria-hidden="true" />
            <div>
              <h1 className="text-lg font-bold leading-tight">Pondit AI</h1>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Multimodal Personal AI Agent
              </p>
            </div>
          </div>

          <nav aria-label="Primary" className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setActiveTab("chat")}
              className={`inline-flex min-h-10 items-center gap-1.5 rounded-lg px-3 text-sm font-medium ${
                activeTab === "chat" ? "bg-blue-600 text-white" : "hover:bg-slate-100 dark:hover:bg-slate-800"
              }`}
            >
              <Bot className="h-4 w-4" aria-hidden="true" />
              Chat & Voice
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("jobs")}
              className={`inline-flex min-h-10 items-center gap-1.5 rounded-lg px-3 text-sm font-medium ${
                activeTab === "jobs" ? "bg-blue-600 text-white" : "hover:bg-slate-100 dark:hover:bg-slate-800"
              }`}
            >
              <Briefcase className="h-4 w-4" aria-hidden="true" />
              Govt Jobs & Quiz
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("coding")}
              className={`inline-flex min-h-10 items-center gap-1.5 rounded-lg px-3 text-sm font-medium ${
                activeTab === "coding" ? "bg-blue-600 text-white" : "hover:bg-slate-100 dark:hover:bg-slate-800"
              }`}
            >
              <Code2 className="h-4 w-4" aria-hidden="true" />
              Coding
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("documents")}
              className={`inline-flex min-h-10 items-center gap-1.5 rounded-lg px-3 text-sm font-medium ${
                activeTab === "documents" ? "bg-blue-600 text-white" : "hover:bg-slate-100 dark:hover:bg-slate-800"
              }`}
            >
              <FileText className="h-4 w-4" aria-hidden="true" />
              Documents
            </button>
            {user?.role === "admin" && (
              <button
                type="button"
                onClick={() => setActiveTab("admin")}
                className={`inline-flex min-h-10 items-center gap-1.5 rounded-lg px-3 text-sm font-medium ${
                  activeTab === "admin" ? "bg-blue-600 text-white" : "hover:bg-slate-100 dark:hover:bg-slate-800"
                }`}
              >
                <Shield className="h-4 w-4" aria-hidden="true" />
                Admin
              </button>
            )}
          </nav>

          <div>
            {user ? (
              <div className="flex items-center gap-3">
                <span className="inline-flex items-center gap-1.5 text-sm font-medium">
                  <UserCheck className="h-4 w-4 text-emerald-600" aria-hidden="true" />
                  {user.full_name}
                </span>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="inline-flex min-h-10 items-center gap-1 rounded-lg border border-slate-300 px-3 text-xs font-medium hover:bg-slate-100 dark:border-slate-600 dark:hover:bg-slate-800"
                >
                  <LogOut className="h-3.5 w-3.5" aria-hidden="true" />
                  Logout
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setActiveTab("auth")}
                className="min-h-10 rounded-lg bg-blue-600 px-4 text-sm font-medium text-white hover:bg-blue-700"
              >
                Sign In
              </button>
            )}
          </div>
        </div>
      </header>

      <main id="main-content" tabIndex={-1} className="mx-auto max-w-6xl px-4 py-6">
        {activeTab === "chat" && <ChatInterface user={user} />}
        {activeTab === "jobs" && <GovtJobsPanel />}
        {activeTab === "coding" && <CodingPanel />}
        {activeTab === "documents" && <DocumentsPanel user={user} />}
        {activeTab === "admin" && <AdminDashboard user={user} />}
        {activeTab === "auth" && (
          <AuthPanel
            onAuthSuccess={(u) => {
              setUser(u);
              setActiveTab("chat");
            }}
          />
        )}
      </main>
    </div>
  );
}

export default App;
