import { Eye, EyeOff, LogIn, UserPlus } from "lucide-react";
import { type FormEvent, useId, useState } from "react";
import { api, setTokens, type UserProfile } from "../services/api";

interface AuthPanelProps {
  onAuthSuccess: (user: UserProfile) => void;
}

export function AuthPanel({ onAuthSuccess }: AuthPanelProps) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const nameId = useId();
  const emailId = useId();
  const passId = useId();
  const headingId = useId();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (mode === "register") {
        await api.register(fullName, email, password);
      }
      const tokens = await api.login(email, password);
      setTokens(tokens.access_token, tokens.refresh_token);
      const user = await api.getMe();
      onAuthSuccess(user);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="mx-auto max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-700 dark:bg-slate-800">
      <div className="mb-5 flex gap-2 rounded-xl bg-slate-100 p-1 dark:bg-slate-900">
        <button
          type="button"
          onClick={() => {
            setMode("login");
            setError(null);
          }}
          className={`flex flex-1 items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition ${
            mode === "login"
              ? "bg-blue-600 text-white"
              : "text-slate-700 hover:bg-slate-200 dark:text-slate-300 dark:hover:bg-slate-800"
          }`}
        >
          <LogIn className="h-4 w-4" aria-hidden="true" />
          Login
        </button>
        <button
          type="button"
          onClick={() => {
            setMode("register");
            setError(null);
          }}
          className={`flex flex-1 items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition ${
            mode === "register"
              ? "bg-blue-600 text-white"
              : "text-slate-700 hover:bg-slate-200 dark:text-slate-300 dark:hover:bg-slate-800"
          }`}
        >
          <UserPlus className="h-4 w-4" aria-hidden="true" />
          Register
        </button>
      </div>

      <h2 id={headingId} className="mb-4 text-lg font-semibold">
        {mode === "login" ? "Sign in to Pondit AI" : "Create your Pondit AI account"}
      </h2>

      {error && (
        <div
          role="alert"
          aria-live="assertive"
          className="mb-4 rounded-lg border border-red-300 bg-red-50 px-3 py-2 text-sm text-red-800 dark:border-red-800 dark:bg-red-950 dark:text-red-200"
        >
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} aria-labelledby={headingId} className="space-y-4">
        {mode === "register" && (
          <div>
            <label htmlFor={nameId} className="mb-1 block text-sm font-medium">
              Full Name <span aria-hidden="true">*</span>
            </label>
            <input
              id={nameId}
              name="full_name"
              type="text"
              required
              minLength={2}
              autoComplete="name"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="min-h-12 w-full rounded-lg border border-slate-300 bg-transparent px-3 py-2 dark:border-slate-600"
            />
          </div>
        )}

        <div>
          <label htmlFor={emailId} className="mb-1 block text-sm font-medium">
            Email <span aria-hidden="true">*</span>
          </label>
          <input
            id={emailId}
            name="email"
            type="email"
            required
            autoComplete="username"
            autoCorrect="off"
            autoCapitalize="none"
            spellCheck={false}
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="min-h-12 w-full rounded-lg border border-slate-300 bg-transparent px-3 py-2 dark:border-slate-600"
          />
        </div>

        <div>
          <label htmlFor={passId} className="mb-1 block text-sm font-medium">
            Password <span aria-hidden="true">*</span>
          </label>
          <div className="relative flex items-center">
            <input
              id={passId}
              name="password"
              type={showPassword ? "text" : "password"}
              required
              minLength={8}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="min-h-12 w-full rounded-lg border border-slate-300 bg-transparent px-3 py-2 pr-12 dark:border-slate-600"
            />
            <button
              type="button"
              aria-pressed={showPassword}
              aria-label={showPassword ? "Hide password" : "Show password"}
              onClick={() => setShowPassword((prev) => !prev)}
              className="absolute right-2 rounded-md p-2 text-slate-500 hover:text-slate-800 dark:hover:text-slate-200"
            >
              {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="min-h-12 w-full rounded-lg bg-blue-600 px-4 py-2 font-medium text-white transition hover:bg-blue-700 disabled:opacity-60"
        >
          {loading ? "Please wait..." : mode === "login" ? "Sign In" : "Create Account"}
        </button>
      </form>
    </section>
  );
}
