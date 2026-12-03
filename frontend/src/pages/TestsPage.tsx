import { CheckCircle2, Plus, Send, Trash2, UserPlus } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import {
  addQuestion,
  assignTestToCandidate,
  createTest,
  getCandidates,
  getTest,
  getTestAssignments,
  getTests,
  updateTestStatus,
  type AssignmentWithCandidate,
  type Candidate,
  type QuestionOption,
  type TestDetail,
  type TestSummary,
} from "@/api/client";
import { TopNav } from "@/components/TopNav";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/context/AuthContext";
import { cn } from "@/lib/utils";

export default function TestsPage() {
  const [tests, setTests] = useState<TestSummary[]>([]);
  const [selected, setSelected] = useState<TestDetail | null>(null);
  const [newTestTitle, setNewTestTitle] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [publishing, setPublishing] = useState(false);
  const { logout } = useAuth();
  const navigate = useNavigate();

  const loadTests = () => getTests().then(setTests).catch((err) => setError(err.message));

  useEffect(() => {
    loadTests();
  }, []);

  const openTest = (id: number) => getTest(id).then(setSelected).catch((err) => setError(err.message));

  const onCreateTest = async (e: FormEvent) => {
    e.preventDefault();
    try {
      const test = await createTest(newTestTitle);
      setNewTestTitle("");
      await loadTests();
      setSelected(test);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create test");
    }
  };

  const onPublish = async () => {
    if (!selected) return;
    setPublishing(true);
    setError(null);
    try {
      const updated = await updateTestStatus(selected.id, selected.status === "published" ? "draft" : "published");
      setSelected(updated);
      loadTests();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update test status");
    } finally {
      setPublishing(false);
    }
  };

  const onLogout = () => {
    logout();
    navigate("/tenant/login");
  };

  return (
    <div className="min-h-screen bg-black">
      <TopNav onLogout={onLogout} />

      <main className="mx-auto max-w-6xl px-6 py-8">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight">Tests</h1>
            <p className="text-sm text-zinc-400">Author assessments manually with MCQ or text questions</p>
          </div>
        </div>

        {error && <p className="mb-4 text-sm text-red-400">{error}</p>}

        <Card className="mb-6">
          <CardContent className="pt-6">
            <form onSubmit={onCreateTest} className="flex items-end gap-3">
              <div className="flex-1">
                <Label htmlFor="new-test">New test title</Label>
                <Input
                  id="new-test"
                  placeholder="e.g. Backend Screening"
                  value={newTestTitle}
                  onChange={(e) => setNewTestTitle(e.target.value)}
                  required
                />
              </div>
              <Button type="submit">
                <Plus className="h-4 w-4" />
                Create test
              </Button>
            </form>
          </CardContent>
        </Card>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-[280px_1fr]">
          <div className="flex flex-col gap-2">
            {tests.map((t) => (
              <button
                key={t.id}
                onClick={() => openTest(t.id)}
                className={cn(
                  "flex items-center justify-between rounded-lg border border-zinc-800 bg-zinc-950 px-4 py-3 text-left text-sm transition-colors hover:border-zinc-600",
                  selected?.id === t.id && "border-zinc-500 bg-zinc-900"
                )}
              >
                <span className="font-medium">{t.title}</span>
                <Badge variant={t.status === "published" ? "success" : "secondary"}>{t.status}</Badge>
              </button>
            ))}
            {tests.length === 0 && (
              <p className="px-1 text-sm text-zinc-600">No tests yet — create one above.</p>
            )}
          </div>

          {selected && (
            <Card>
              <CardHeader className="flex-row items-center justify-between space-y-0">
                <div>
                  <CardTitle>{selected.title}</CardTitle>
                  <p className="mt-1 text-sm text-zinc-400">
                    {selected.questions.length} question{selected.questions.length === 1 ? "" : "s"}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant={selected.status === "published" ? "success" : "secondary"}>
                    {selected.status}
                  </Badge>
                  <Button onClick={onPublish} disabled={publishing} variant={selected.status === "published" ? "outline" : "default"}>
                    <Send className="h-4 w-4" />
                    {selected.status === "published"
                      ? publishing
                        ? "Unpublishing..."
                        : "Unpublish"
                      : publishing
                        ? "Submitting..."
                        : "Submit test (Publish)"}
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <QuestionEditor test={selected} onChanged={() => openTest(selected.id)} />
                {selected.status === "published" && <AssignmentPanel testId={selected.id} />}
              </CardContent>
            </Card>
          )}
        </div>
      </main>
    </div>
  );
}

function AssignmentPanel({ testId }: { testId: number }) {
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [assignments, setAssignments] = useState<AssignmentWithCandidate[]>([]);
  const [candidateId, setCandidateId] = useState<string>("");
  const [error, setError] = useState<string | null>(null);
  const [assigning, setAssigning] = useState(false);

  const load = () => {
    getCandidates().then(setCandidates).catch((err) => setError(err.message));
    getTestAssignments(testId).then(setAssignments).catch((err) => setError(err.message));
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [testId]);

  const assignedIds = new Set(assignments.map((a) => a.candidate_id));
  const availableCandidates = candidates.filter((c) => !assignedIds.has(c.id));

  const onAssign = async (e: FormEvent) => {
    e.preventDefault();
    if (!candidateId) return;
    setAssigning(true);
    setError(null);
    try {
      await assignTestToCandidate(testId, Number(candidateId));
      setCandidateId("");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not assign test");
    } finally {
      setAssigning(false);
    }
  };

  return (
    <div className="mt-6 border-t border-zinc-800 pt-6">
      <h3 className="mb-3 text-sm font-semibold">Assign to candidates</h3>

      <form onSubmit={onAssign} className="mb-4 flex items-end gap-3">
        <div className="flex-1">
          <Label htmlFor="assign-candidate">Candidate</Label>
          <select
            id="assign-candidate"
            value={candidateId}
            onChange={(e) => setCandidateId(e.target.value)}
            className="w-full rounded-md border border-zinc-700 bg-zinc-950 px-3 py-1.5 text-sm text-white focus:outline-none focus:ring-1 focus:ring-zinc-500"
          >
            <option value="">Select a candidate...</option>
            {availableCandidates.map((c) => (
              <option key={c.id} value={c.id}>
                {c.full_name} ({c.email})
              </option>
            ))}
          </select>
        </div>
        <Button type="submit" disabled={assigning || !candidateId}>
          <UserPlus className="h-4 w-4" />
          {assigning ? "Assigning..." : "Assign"}
        </Button>
      </form>

      {error && <p className="mb-3 text-sm text-red-400">{error}</p>}

      {assignments.length > 0 ? (
        <ul className="flex flex-col gap-2">
          {assignments.map((a) => (
            <li
              key={a.id}
              className="flex items-center justify-between rounded-md border border-zinc-800 bg-zinc-950 px-3 py-2 text-sm"
            >
              <span>
                {a.candidate.full_name} <span className="text-zinc-500">({a.candidate.email})</span>
              </span>
              <Badge variant={a.status === "submitted" ? "success" : "secondary"}>
                {a.status === "submitted"
                  ? `Submitted ${a.mcq_total_count !== null ? `(${a.mcq_correct_count}/${a.mcq_total_count})` : ""}`
                  : "Assigned"}
              </Badge>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-zinc-600">No candidates assigned yet.</p>
      )}
    </div>
  );
}

function QuestionEditor({ test, onChanged }: { test: TestDetail; onChanged: () => void }) {
  const [prompt, setPrompt] = useState("");
  const [type, setType] = useState<"mcq_single" | "text">("mcq_single");
  const [options, setOptions] = useState<QuestionOption[]>([
    { text: "", is_correct: true },
    { text: "", is_correct: false },
  ]);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const setOptionText = (i: number, text: string) => {
    const next = [...options];
    next[i] = { ...next[i], text };
    setOptions(next);
  };

  const setCorrect = (i: number) => {
    setOptions(options.map((o, idx) => ({ ...o, is_correct: idx === i })));
  };

  const onAddQuestion = async (e: FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await addQuestion(test.id, {
        prompt,
        type,
        options: type === "mcq_single" ? options.filter((o) => o.text.trim()) : [],
      });
      setPrompt("");
      setOptions([
        { text: "", is_correct: true },
        { text: "", is_correct: false },
      ]);
      onChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add question");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex flex-col gap-6">
      {test.questions.length > 0 && (
        <ol className="flex flex-col gap-3">
          {test.questions.map((q, i) => (
            <li key={q.id} className="rounded-lg border border-zinc-800 bg-zinc-950 p-4">
              <div className="flex items-start gap-2">
                <span className="mt-0.5 flex h-5 w-5 flex-shrink-0 items-center justify-center rounded-full bg-zinc-800 text-xs">
                  {i + 1}
                </span>
                <div className="flex-1">
                  <p className="text-sm font-medium">{q.prompt}</p>
                  <Badge variant="outline" className="mt-2">
                    {q.type === "mcq_single" ? "Multiple choice" : "Text answer"}
                  </Badge>
                  {q.options.length > 0 && (
                    <ul className="mt-2 flex flex-col gap-1">
                      {q.options.map((o) => (
                        <li key={o.id} className="flex items-center gap-1.5 text-xs text-zinc-400">
                          {o.is_correct ? (
                            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" />
                          ) : (
                            <span className="h-3.5 w-3.5" />
                          )}
                          {o.text}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            </li>
          ))}
        </ol>
      )}

      <form onSubmit={onAddQuestion} className="flex flex-col gap-3 rounded-lg border border-zinc-800 bg-zinc-950/50 p-4">
        <h3 className="text-sm font-semibold">Add question</h3>
        <div>
          <Label htmlFor="prompt">Prompt</Label>
          <Input id="prompt" value={prompt} onChange={(e) => setPrompt(e.target.value)} required />
        </div>
        <div>
          <Label htmlFor="q-type">Type</Label>
          <select
            id="q-type"
            value={type}
            onChange={(e) => setType(e.target.value as "mcq_single" | "text")}
            className="w-full rounded-md border border-zinc-700 bg-zinc-950 px-3 py-1.5 text-sm text-white focus:outline-none focus:ring-1 focus:ring-zinc-500"
          >
            <option value="mcq_single">Multiple choice (single correct)</option>
            <option value="text">Text answer</option>
          </select>
        </div>

        {type === "mcq_single" && (
          <div className="flex flex-col gap-2">
            <Label>Options (select the correct one)</Label>
            {options.map((o, i) => (
              <div key={i} className="flex items-center gap-2">
                <input
                  type="radio"
                  name="correct"
                  checked={o.is_correct}
                  onChange={() => setCorrect(i)}
                  className="h-4 w-4 accent-white"
                />
                <Input
                  placeholder={`Option ${i + 1}`}
                  value={o.text}
                  onChange={(e) => setOptionText(i, e.target.value)}
                />
                {options.length > 2 && (
                  <button
                    type="button"
                    onClick={() => setOptions(options.filter((_, idx) => idx !== i))}
                    className="text-zinc-600 hover:text-red-400"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </div>
            ))}
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="w-fit"
              onClick={() => setOptions([...options, { text: "", is_correct: false }])}
            >
              <Plus className="h-3.5 w-3.5" />
              Add option
            </Button>
          </div>
        )}

        {error && <p className="text-sm text-red-400">{error}</p>}
        <Button type="submit" className="w-fit" disabled={submitting}>
          {submitting ? "Adding..." : "Add question"}
        </Button>
      </form>
    </div>
  );
}
