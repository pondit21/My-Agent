import { Code2 } from "lucide-react";
import { type FormEvent, useId, useState } from "react";
import { api } from "../services/api";

export function CodingPanel() {
  const [taskType, setTaskType] = useState("explain");
  const [tech, setTech] = useState("Python / FastAPI");
  const [prompt, setPrompt] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const taskId = useId();
  const techId = useId();
  const promptId = useId();
  const errId = useId();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!prompt.trim()) return;
    setLoading(true);
    setAnswer(null);
    try {
      const res = await api.codingAssist({
        task_type: taskType,
        topic_or_language: tech,
        prompt,
        error_message: errorMsg.trim() || undefined,
        language: "bn",
        provider: "auto",
      });
      setAnswer(res.answer);
    } catch (err) {
      setAnswer(err instanceof Error ? err.message : "Coding request failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <Code2 className="h-5 w-5 text-blue-600" aria-hidden="true" />
          Coding Assistant
        </h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label htmlFor={taskId} className="mb-1 block text-xs font-medium">
                Task Type
              </label>
              <select
                id={taskId}
                value={taskType}
                onChange={(e) => setTaskType(e.target.value)}
                className="min-h-11 w-full rounded-lg border border-slate-300 bg-transparent px-3 text-sm dark:border-slate-600"
              >
                <option value="explain">Explain Code</option>
                <option value="generate">Generate Code</option>
                <option value="debug">Debug Error</option>
                <option value="review">Review Code</option>
                <option value="structure">Project Structure</option>
                <option value="exercise">Coding Exercise</option>
              </select>
            </div>
            <div>
              <label htmlFor={techId} className="mb-1 block text-xs font-medium">
                Technology
              </label>
              <input
                id={techId}
                type="text"
                value={tech}
                onChange={(e) => setTech(e.target.value)}
                className="min-h-11 w-full rounded-lg border border-slate-300 bg-transparent px-3 text-sm dark:border-slate-600"
              />
            </div>
          </div>

          <div>
            <label htmlFor={promptId} className="mb-1 block text-xs font-medium">
              Code / Question <span aria-hidden="true">*</span>
            </label>
            <textarea
              id={promptId}
              rows={5}
              required
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="আপনার কোড বা প্রশ্ন লিখুন..."
              className="w-full rounded-xl border border-slate-300 bg-transparent p-3 font-mono text-sm dark:border-slate-600"
            />
          </div>

          {taskType === "debug" && (
            <div>
              <label htmlFor={errId} className="mb-1 block text-xs font-medium">
                Error / Traceback (Optional)
              </label>
              <textarea
                id={errId}
                rows={3}
                value={errorMsg}
                onChange={(e) => setErrorMsg(e.target.value)}
                placeholder="Paste error traceback here..."
                className="w-full rounded-xl border border-slate-300 bg-transparent p-3 font-mono text-xs dark:border-slate-600"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading || !prompt.trim()}
            className="min-h-11 w-full rounded-lg bg-blue-600 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? "Analyzing..." : "Ask CodingAssistantAgent"}
          </button>
        </form>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
        <h2 className="mb-3 text-lg font-semibold">Mentor Response</h2>
        <div className="max-h-[460px] overflow-y-auto whitespace-pre-wrap rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm dark:border-slate-700 dark:bg-slate-900">
          {answer || "বাম পাশের ফর্ম পূরণ করে কোডিং অ্যাসিস্ট্যান্টকে প্রশ্ন করুন।"}
        </div>
      </section>
    </div>
  );
}
