import { Award, Briefcase, ExternalLink } from "lucide-react";
import { type FormEvent, useEffect, useId, useState } from "react";
import { api } from "../services/api";

export function GovtJobsPanel() {
  const [portals, setPortals] = useState<Array<{ name: string; url: string; purpose: string }>>([]);
  const [userEdu, setUserEdu] = useState("hsc");
  const [reqEdu, setReqEdu] = useState("ssc");
  const [age, setAge] = useState(23);
  const [eligResult, setEligResult] = useState<{ is_eligible: boolean; reasons: string[]; note: string } | null>(null);

  const [subject, setSubject] = useState("Bangla");
  const [quizText, setQuizText] = useState<string | null>(null);
  const [quizLoading, setQuizLoading] = useState(false);

  const userEduId = useId();
  const reqEduId = useId();
  const ageId = useId();
  const subjId = useId();

  useEffect(() => {
    api
      .getGovtPortals()
      .then((res) => setPortals(res.official_portals))
      .catch(() => {});
  }, []);

  async function handleEligibility(e: FormEvent) {
    e.preventDefault();
    const res = await api.checkEligibility({
      user_education: userEdu,
      required_education: reqEdu,
      age,
      max_age_limit: 30,
    });
    setEligResult(res);
  }

  async function handleGenerateQuiz() {
    setQuizLoading(true);
    try {
      const res = await api.generateQuiz(subject, 3, "bn", "auto");
      setQuizText(res.quiz);
    } catch (err) {
      setQuizText(err instanceof Error ? err.message : "Failed to generate quiz.");
    } finally {
      setQuizLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
        <h2 className="mb-3 flex items-center gap-2 text-lg font-semibold">
          <Briefcase className="h-5 w-5 text-blue-600" aria-hidden="true" />
          Verified Official Portals
        </h2>
        <ul className="space-y-3">
          {portals.map((p) => (
            <li key={p.url} className="rounded-xl border border-slate-200 p-3 dark:border-slate-700">
              <a
                href={p.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 font-medium text-blue-600 hover:underline dark:text-blue-400"
              >
                {p.name}
                <ExternalLink className="h-4 w-4" aria-hidden="true" />
              </a>
              <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">{p.purpose}</p>
            </li>
          ))}
        </ul>

        <h3 className="mt-6 mb-3 text-base font-semibold">Eligibility Checker (Grade 16–20)</h3>
        <form onSubmit={handleEligibility} className="grid gap-3 sm:grid-cols-3">
          <div>
            <label htmlFor={userEduId} className="mb-1 block text-xs font-medium">
              Your Education
            </label>
            <select
              id={userEduId}
              value={userEdu}
              onChange={(e) => setUserEdu(e.target.value)}
              className="min-h-11 w-full rounded-lg border border-slate-300 bg-transparent px-2 text-sm dark:border-slate-600"
            >
              <option value="ssc">SSC</option>
              <option value="hsc">HSC</option>
              <option value="diploma">Diploma</option>
              <option value="bachelor">Bachelor</option>
              <option value="masters">Masters</option>
            </select>
          </div>
          <div>
            <label htmlFor={reqEduId} className="mb-1 block text-xs font-medium">
              Required
            </label>
            <select
              id={reqEduId}
              value={reqEdu}
              onChange={(e) => setReqEdu(e.target.value)}
              className="min-h-11 w-full rounded-lg border border-slate-300 bg-transparent px-2 text-sm dark:border-slate-600"
            >
              <option value="ssc">SSC</option>
              <option value="hsc">HSC</option>
              <option value="diploma">Diploma</option>
              <option value="bachelor">Bachelor</option>
            </select>
          </div>
          <div>
            <label htmlFor={ageId} className="mb-1 block text-xs font-medium">
              Age
            </label>
            <input
              id={ageId}
              type="number"
              min={14}
              max={65}
              value={age}
              onChange={(e) => setAge(Number(e.target.value))}
              className="min-h-11 w-full rounded-lg border border-slate-300 bg-transparent px-3 text-sm dark:border-slate-600"
            />
          </div>
          <button
            type="submit"
            className="min-h-11 rounded-lg bg-blue-600 px-4 text-sm font-medium text-white hover:bg-blue-700 sm:col-span-3"
          >
            Check Eligibility
          </button>
        </form>

        {eligResult && (
          <div
            role="status"
            className={`mt-3 rounded-xl p-3 text-sm ${
              eligResult.is_eligible
                ? "bg-emerald-50 text-emerald-900 dark:bg-emerald-950 dark:text-emerald-200"
                : "bg-red-50 text-red-900 dark:bg-red-950 dark:text-red-200"
            }`}
          >
            <p className="font-semibold">
              {eligResult.is_eligible ? "Eligible (Baseline Match)" : "Not Eligible"}
            </p>
            {eligResult.reasons.map((r) => (
              <p key={r} className="mt-1 text-xs">
                • {r}
              </p>
            ))}
            <p className="mt-1 text-xs opacity-80">{eligResult.note}</p>
          </div>
        )}
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
        <h2 className="mb-3 flex items-center gap-2 text-lg font-semibold">
          <Award className="h-5 w-5 text-blue-600" aria-hidden="true" />
          MCQ Quiz & Practice
        </h2>
        <div className="flex flex-wrap items-end gap-3">
          <div className="flex-1">
            <label htmlFor={subjId} className="mb-1 block text-xs font-medium">
              Subject
            </label>
            <select
              id={subjId}
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              className="min-h-11 w-full rounded-lg border border-slate-300 bg-transparent px-3 text-sm dark:border-slate-600"
            >
              <option value="Bangla">Bangla</option>
              <option value="English">English</option>
              <option value="Mathematics">Mathematics</option>
              <option value="General Knowledge">General Knowledge</option>
              <option value="ICT">ICT</option>
            </select>
          </div>
          <button
            type="button"
            onClick={() => void handleGenerateQuiz()}
            disabled={quizLoading}
            className="min-h-11 rounded-lg bg-blue-600 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {quizLoading ? "Generating..." : "Generate 3 MCQs"}
          </button>
        </div>

        {quizText && (
          <div className="mt-4 max-h-96 overflow-y-auto whitespace-pre-wrap rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm dark:border-slate-700 dark:bg-slate-900">
            {quizText}
          </div>
        )}
      </section>
    </div>
  );
}
