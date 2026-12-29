import { Bot, Mic, MicOff, Send, User, Volume2 } from "lucide-react";
import { type FormEvent, type KeyboardEvent, useEffect, useId, useRef, useState } from "react";
import { api, type UserProfile } from "../services/api";

interface MessageItem {
  id: string;
  role: "user" | "assistant";
  text: string;
  agent?: string;
  provider?: string;
  language?: "bn" | "en";
}

interface ChatInterfaceProps {
  user: UserProfile | null;
}

export function ChatInterface({ user }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<MessageItem[]>([
    {
      id: "welcome",
      role: "assistant",
      text: "স্বাগতম! আমি পণ্ডিত এআই। সরকারি চাকরি, প্রোগ্রামিং, কুইজ বা ডকুমেন্ট নিয়ে বাংলা বা ইংরেজিতে যেকোনো প্রশ্ন করুন।",
      agent: "PersonalAssistantAgent",
      language: "bn",
    },
  ]);
  const [input, setInput] = useState("");
  const [language, setLanguage] = useState<"auto" | "bn" | "en">("auto");
  const [provider, setProvider] = useState<"auto" | "gemini" | "openai">("auto");
  const [useRag, setUseRag] = useState(false);
  const [loading, setLoading] = useState(false);
  const [recording, setRecording] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const promptId = useId();
  const langId = useId();
  const provId = useId();

  useEffect(() => {
    if (!user) return;
    api
      .getChatHistory("default")
      .then((history) => {
        if (history.length > 0) {
          setMessages(
            history.map((h) => ({
              id: String(h.id),
              role: h.role,
              text: h.message,
              agent: h.agent_name,
              language: h.language === "en" ? "en" : "bn",
            }))
          );
        }
      })
      .catch(() => {});
  }, [user]);

  async function sendMessage() {
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    const userMsg: MessageItem = { id: crypto.randomUUID(), role: "user", text: trimmed };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setStatusMsg(null);
    setLoading(true);

    const botId = !user && !useRag ? crypto.randomUUID() : null;
    try {
      if (botId) {
        setMessages((prev) => [...prev, { id: botId, role: "assistant", text: "" }]);
        await api.streamChat(
          trimmed,
          language,
          provider,
          (chunk) => {
            setMessages((prev) =>
              prev.map((m) => (m.id === botId ? { ...m, text: m.text + chunk } : m))
            );
          },
          (meta) => {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === botId
                  ? { ...m, agent: meta.agent_used, provider: `${meta.provider_used}/${meta.model_used}` }
                  : m
              )
            );
          }
        );
      } else {
        const res = await api.sendChat(trimmed, language, provider, "default", useRag);
        setMessages((prev) => [
          ...prev,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            text: res.reply,
            agent: res.agent_used,
            provider: `${res.provider_used}/${res.model_used}`,
            language: res.detected_language,
          },
        ]);
      }
    } catch (err) {
      if (botId) {
        setMessages((prev) => prev.filter((m) => !(m.id === botId && !m.text)));
      }
      setStatusMsg(err instanceof Error ? err.message : "Failed to get response.");
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    void sendMessage();
  }

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    // Check isComposing so Bangla/IME composition is never interrupted on Enter
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      void sendMessage();
    }
  }

  async function toggleRecording() {
    if (recording && mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      setRecording(false);
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      audioChunksRef.current = [];

      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) audioChunksRef.current.push(ev.data);
      };

      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const audioBlob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        setLoading(true);
        setStatusMsg("Processing voice input...");
        try {
          const res = await api.voiceAsk(audioBlob, provider);
          setMessages((prev) => [
            ...prev,
            { id: crypto.randomUUID(), role: "user", text: res.transcribed_text },
            {
              id: crypto.randomUUID(),
              role: "assistant",
              text: res.reply,
              agent: res.agent_used,
              provider: `${res.provider_used}/${res.model_used}`,
              language: res.detected_language,
            },
          ]);
          const audio = new Audio(`data:audio/mpeg;base64,${res.audio_base64}`);
          void audio.play();
          setStatusMsg(null);
        } catch (err) {
          setStatusMsg(err instanceof Error ? err.message : "Voice request failed.");
        } finally {
          setLoading(false);
        }
      };

      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecording(true);
      setStatusMsg("Recording... Click microphone again to send.");
    } catch {
      setStatusMsg("Microphone access denied or unavailable.");
    }
  }

  async function playTTS(text: string, lang: "bn" | "en" = "bn") {
    try {
      const blob = await api.textToSpeech(text, lang);
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onended = () => URL.revokeObjectURL(url);
      void audio.play();
    } catch {
      setStatusMsg("Could not play Text-to-Speech audio.");
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-white p-3 dark:border-slate-700 dark:bg-slate-800">
        <div>
          <label htmlFor={langId} className="mr-2 text-xs font-medium text-slate-600 dark:text-slate-300">
            Language
          </label>
          <select
            id={langId}
            value={language}
            onChange={(e) => setLanguage(e.target.value as "auto" | "bn" | "en")}
            className="rounded-lg border border-slate-300 bg-transparent px-2 py-1.5 text-sm dark:border-slate-600"
          >
            <option value="auto">Auto (Bangla / English)</option>
            <option value="bn">Bangla (বাংলা)</option>
            <option value="en">English</option>
          </select>
        </div>

        <div>
          <label htmlFor={provId} className="mr-2 text-xs font-medium text-slate-600 dark:text-slate-300">
            AI Model
          </label>
          <select
            id={provId}
            value={provider}
            onChange={(e) => setProvider(e.target.value as "auto" | "gemini" | "openai")}
            className="rounded-lg border border-slate-300 bg-transparent px-2 py-1.5 text-sm dark:border-slate-600"
          >
            <option value="auto">Default</option>
            <option value="gemini">Google Gemini</option>
            <option value="openai">OpenAI</option>
          </select>
        </div>

        {user && (
          <label className="ml-auto flex cursor-pointer items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={useRag}
              onChange={(e) => setUseRag(e.target.checked)}
              className="h-4 w-4 accent-blue-600"
            />
            Use Uploaded Docs (RAG)
          </label>
        )}
      </div>

      <div
        className="flex h-[460px] flex-col gap-3 overflow-y-auto rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-800"
        aria-live="polite"
      >
        {messages.map((m) => (
          <div
            key={m.id}
            className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                m.role === "user"
                  ? "bg-blue-600 text-white"
                  : "border border-slate-200 bg-slate-50 text-slate-900 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
              }`}
            >
              <div className="mb-1 flex items-center gap-2 text-xs opacity-75">
                {m.role === "user" ? (
                  <User className="h-3.5 w-3.5" aria-hidden="true" />
                ) : (
                  <Bot className="h-3.5 w-3.5" aria-hidden="true" />
                )}
                <span>{m.role === "user" ? "You" : m.agent || "Pondit AI"}</span>
                {m.provider && <span>• {m.provider}</span>}
              </div>
              <p className="whitespace-pre-wrap">{m.text}</p>
              {m.role === "assistant" && (
                <button
                  type="button"
                  onClick={() => void playTTS(m.text, m.language || "bn")}
                  className="mt-2 inline-flex items-center gap-1 rounded-md px-2 py-1 text-xs text-blue-600 hover:bg-blue-50 dark:text-blue-400 dark:hover:bg-slate-800"
                >
                  <Volume2 className="h-3.5 w-3.5" aria-hidden="true" />
                  Listen
                </button>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="text-sm text-slate-500 dark:text-slate-400">Pondit AI is thinking...</div>
        )}
      </div>

      {statusMsg && (
        <div role="status" aria-live="polite" className="text-sm text-amber-600 dark:text-amber-400">
          {statusMsg}
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex items-end gap-2">
        <div className="flex-1">
          <label htmlFor={promptId} className="visually-hidden">
            Ask Pondit AI a question
          </label>
          <textarea
            id={promptId}
            rows={2}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="বাংলা বা ইংরেজিতে প্রশ্ন লিখুন... (Enter to send, Shift+Enter for new line)"
            className="w-full resize-y rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm dark:border-slate-600 dark:bg-slate-800"
          />
        </div>

        <button
          type="button"
          onClick={() => void toggleRecording()}
          aria-pressed={recording}
          aria-label={recording ? "Stop voice recording" : "Start voice recording"}
          className={`flex min-h-12 min-w-12 items-center justify-center rounded-xl border px-3 transition ${
            recording
              ? "border-red-500 bg-red-600 text-white"
              : "border-slate-300 bg-white text-slate-700 hover:bg-slate-100 dark:border-slate-600 dark:bg-slate-800 dark:text-slate-200"
          }`}
        >
          {recording ? <MicOff className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
        </button>

        <button
          type="submit"
          disabled={loading || !input.trim()}
          aria-label="Send message"
          className="flex min-h-12 min-w-12 items-center justify-center rounded-xl bg-blue-600 px-4 text-white transition hover:bg-blue-700 disabled:opacity-50"
        >
          <Send className="h-5 w-5" aria-hidden="true" />
        </button>
      </form>
    </div>
  );
}
