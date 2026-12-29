import { FileText, Trash2, Upload } from "lucide-react";
import { type FormEvent, useEffect, useId, useState } from "react";
import { api, type DocumentItem, type UserProfile } from "../services/api";

interface DocumentsPanelProps {
  user: UserProfile | null;
}

export function DocumentsPanel({ user }: DocumentsPanelProps) {
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [selectedDocId, setSelectedDocId] = useState<number | null>(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const fileInputId = useId();
  const questionId = useId();

  async function refreshDocs() {
    if (!user) return;
    try {
      const list = await api.listDocuments();
      setDocs(list);
      if (list.length > 0 && !selectedDocId) setSelectedDocId(list[0].id);
    } catch {}
  }

  useEffect(() => {
    void refreshDocs();
  }, [user]);

  if (!user) {
    return (
      <div className="rounded-2xl border border-slate-200 bg-white p-6 text-sm dark:border-slate-700 dark:bg-slate-800">
        Please sign in first to upload PDF, DOCX, TXT, or Image files and ask questions from them.
      </div>
    );
  }

  async function handleUpload(file: File | undefined) {
    if (!file) return;
    setLoading(true);
    setStatusMsg(null);
    try {
      const doc = await api.uploadDocument(file);
      setDocs((prev) => [doc, ...prev]);
      setSelectedDocId(doc.id);
      setStatusMsg(`Uploaded & extracted: ${doc.filename}`);
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setLoading(false);
    }
  }

  async function handleAsk(e: FormEvent) {
    e.preventDefault();
    if (!selectedDocId || !question.trim()) return;
    setLoading(true);
    setAnswer(null);
    try {
      const res = await api.askDocument(selectedDocId, question, "bn", "auto");
      setAnswer(res.answer);
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : "Failed to answer question.");
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(id: number) {
    await api.deleteDocument(id);
    setDocs((prev) => prev.filter((d) => d.id !== id));
    if (selectedDocId === id) setSelectedDocId(null);
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
        <h2 className="mb-3 flex items-center gap-2 text-lg font-semibold">
          <Upload className="h-5 w-5 text-blue-600" aria-hidden="true" />
          Upload Document (PDF, DOCX, TXT, Image)
        </h2>

        <label
          htmlFor={fileInputId}
          className="flex min-h-24 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 p-4 text-sm hover:border-blue-500 dark:border-slate-600"
        >
          <span>Click to choose a file (Max 10 MB)</span>
          <input
            id={fileInputId}
            type="file"
            accept=".pdf,.docx,.txt,.png,.jpg,.jpeg,.webp"
            onChange={(e) => void handleUpload(e.target.files?.[0])}
            className="visually-hidden"
          />
        </label>

        {statusMsg && (
          <p role="status" className="mt-3 text-sm text-blue-600 dark:text-blue-400">
            {statusMsg}
          </p>
        )}

        <ul className="mt-4 space-y-2">
          {docs.map((d) => (
            <li
              key={d.id}
              className={`flex items-center justify-between rounded-xl border p-3 ${
                selectedDocId === d.id
                  ? "border-blue-500 bg-blue-50/50 dark:bg-blue-950/30"
                  : "border-slate-200 dark:border-slate-700"
              }`}
            >
              <button
                type="button"
                onClick={() => setSelectedDocId(d.id)}
                className="flex flex-1 items-center gap-2 text-left text-sm font-medium"
              >
                <FileText className="h-4 w-4 text-blue-600" aria-hidden="true" />
                <span>{d.filename}</span>
                <span className="text-xs uppercase opacity-60">({d.file_type})</span>
              </button>
              <button
                type="button"
                aria-label={`Delete ${d.filename}`}
                onClick={() => void handleDelete(d.id)}
                className="rounded-md p-2 text-red-600 hover:bg-red-50 dark:hover:bg-red-950"
              >
                <Trash2 className="h-4 w-4" aria-hidden="true" />
              </button>
            </li>
          ))}
        </ul>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
        <h2 className="mb-3 text-lg font-semibold">Ask Questions About Selected Document</h2>
        <form onSubmit={handleAsk} className="space-y-3">
          <div>
            <label htmlFor={questionId} className="mb-1 block text-xs font-medium">
              Your Question
            </label>
            <textarea
              id={questionId}
              rows={3}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="এই ডকুমেন্টের মূল সারসংক্ষেপ ও গুরুত্বপূর্ণ তথ্য দাও..."
              className="w-full rounded-xl border border-slate-300 bg-transparent p-3 text-sm dark:border-slate-600"
            />
          </div>
          <button
            type="submit"
            disabled={loading || !selectedDocId || !question.trim()}
            className="min-h-11 rounded-lg bg-blue-600 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? "Analyzing..." : "Ask DocumentReaderAgent"}
          </button>
        </form>

        {answer && (
          <div className="mt-4 max-h-80 overflow-y-auto whitespace-pre-wrap rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm dark:border-slate-700 dark:bg-slate-900">
            {answer}
          </div>
        )}
      </section>
    </div>
  );
}
