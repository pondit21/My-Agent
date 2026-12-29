const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const API_V1 = `${API_BASE}/api/v1`;

export interface UserProfile {
  id: number;
  full_name: string;
  email: string;
  role: string;
  is_active: boolean;
}

export interface ChatResponse {
  reply: string;
  detected_language: "bn" | "en";
  agent_used: string;
  intent: string;
  provider_used: string;
  model_used: string;
}

export interface ChatHistoryItem {
  id: number;
  session_id: string;
  role: "user" | "assistant";
  message: string;
  agent_name?: string;
  language: string;
  created_at: string;
}

export interface DocumentItem {
  id: number;
  filename: string;
  file_type: string;
  extracted_preview: string;
  summary?: string;
  created_at: string;
}

export interface VoiceAskResponse {
  transcribed_text: string;
  detected_language: "bn" | "en";
  reply: string;
  audio_base64: string;
  agent_used: string;
  provider_used: string;
  model_used: string;
}

function getToken(): string | null {
  return localStorage.getItem("pondit_access_token");
}

export function setTokens(access: string, refresh: string): void {
  localStorage.setItem("pondit_access_token", access);
  localStorage.setItem("pondit_refresh_token", refresh);
}

export function clearTokens(): void {
  localStorage.removeItem("pondit_access_token");
  localStorage.removeItem("pondit_refresh_token");
}

async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers || {});
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && !(options.body instanceof URLSearchParams) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_V1}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  register: (full_name: string, email: string, password: string) =>
    apiFetch<UserProfile>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ full_name, email, password }),
    }),

  login: async (email: string, password: string) => {
    const body = new URLSearchParams({ username: email, password });
    return apiFetch<{ access_token: string; refresh_token: string }>("/auth/login", {
      method: "POST",
      body,
    });
  },

  getMe: () => apiFetch<UserProfile>("/auth/me"),

  sendChat: (message: string, language: string, provider: string, session_id = "default", use_rag = false) => {
    const endpoint = getToken() ? "/chat/with-memory" : "/chat";
    return apiFetch<ChatResponse>(endpoint, {
      method: "POST",
      body: JSON.stringify({ message, language, provider, session_id, use_rag }),
    });
  },

  streamChat: async (
    message: string,
    language: string,
    provider: string,
    onChunk: (chunk: string) => void,
    onDone: (meta: { agent_used: string; provider_used: string; model_used: string }) => void
  ) => {
    const res = await fetch(`${API_V1}/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, language, provider }),
    });
    if (!res.ok || !res.body) {
      const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
      throw new Error(err.detail || `Streaming failed (${res.status})`);
    }
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed.startsWith("data:")) continue;
        const payload = JSON.parse(trimmed.slice(5).trim()) as {
          chunk?: string;
          done?: boolean;
          agent_used?: string;
          provider_used?: string;
          model_used?: string;
        };
        if (payload.chunk) onChunk(payload.chunk);
        if (payload.done) {
          onDone({
            agent_used: payload.agent_used || "Pondit AI",
            provider_used: payload.provider_used || "",
            model_used: payload.model_used || "",
          });
        }
      }
    }
  },

  getChatHistory: (sessionId: string) =>
    apiFetch<ChatHistoryItem[]>(`/chat/history/${encodeURIComponent(sessionId)}`),

  getProviders: () =>
    apiFetch<{ default_provider: string; configured_providers: Record<string, boolean> }>("/chat/providers"),

  voiceAsk: (audioBlob: Blob, provider = "auto") => {
    const form = new FormData();
    form.append("audio", audioBlob, "recording.webm");
    form.append("provider", provider);
    return apiFetch<VoiceAskResponse>("/voice/ask", { method: "POST", body: form });
  },

  textToSpeech: async (text: string, language: "bn" | "en") => {
    const res = await fetch(`${API_V1}/voice/tts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language }),
    });
    if (!res.ok) throw new Error("TTS failed");
    return res.blob();
  },

  uploadDocument: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return apiFetch<DocumentItem>("/documents/upload", { method: "POST", body: form });
  },

  listDocuments: () => apiFetch<DocumentItem[]>("/documents"),

  askDocument: (docId: number, question: string, language: "bn" | "en", provider = "auto") =>
    apiFetch<{ answer: string; agent_used: string }>(`/documents/${docId}/ask`, {
      method: "POST",
      body: JSON.stringify({ question, language, provider }),
    }),

  deleteDocument: (docId: number) =>
    apiFetch<{ message: string }>(`/documents/${docId}`, { method: "DELETE" }),

  getGovtPortals: () =>
    apiFetch<{ official_portals: Array<{ name: string; url: string; purpose: string }> }>("/jobs/portals"),

  checkEligibility: (payload: {
    user_education: string;
    required_education: string;
    age: number;
    max_age_limit: number;
  }) =>
    apiFetch<{ is_eligible: boolean; reasons: string[]; note: string }>("/jobs/eligibility-check", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  generateQuiz: (subject: string, num_questions: number, language: "bn" | "en", provider = "auto") =>
    apiFetch<{ quiz: string; subject: string }>("/jobs/quiz/generate", {
      method: "POST",
      body: JSON.stringify({ subject, num_questions, language, provider }),
    }),

  getAdminStats: () =>
    apiFetch<Record<string, number>>("/admin/stats"),

  listUsers: () =>
    apiFetch<UserProfile[]>("/admin/users"),

  toggleUserActive: (userId: number) =>
    apiFetch<UserProfile>(`/admin/users/${userId}/toggle-active`, { method: "PATCH" }),

  codingAssist: (payload: {
    task_type: string;
    topic_or_language: string;
    prompt: string;
    error_message?: string;
    language: "bn" | "en";
    provider: string;
  }) =>
    apiFetch<{ task_type: string; answer: string; agent_used: string; provider_used: string; model_used: string }>(
      "/coding/assist",
      { method: "POST", body: JSON.stringify(payload) }
    ),

  saveJob: (payload: {
    title: string;
    organization: string;
    grade_range?: string;
    source_url: string;
  }) =>
    apiFetch<{ id: number; title: string; organization: string; source_url: string }>("/jobs/save", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listSavedJobs: () =>
    apiFetch<Array<{ id: number; title: string; organization: string; grade_range?: string; source_url: string }>>(
      "/jobs/saved"
    ),

  deleteSavedJob: (jobId: number) =>
    apiFetch<{ message: string }>(`/jobs/saved/${jobId}`, { method: "DELETE" }),
};
