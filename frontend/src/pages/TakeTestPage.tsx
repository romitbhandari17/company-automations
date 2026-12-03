import { ArrowLeft, CheckCircle2 } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import {
  getMyAssignmentDetail,
  submitMyAssignment,
  type CandidateTestDetail,
  type SubmissionResult,
} from "@/api/client";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

type AnswerState = Record<number, { option_id?: number; text_answer?: string }>;

export default function TakeTestPage() {
  const { assignmentId } = useParams<{ assignmentId: string }>();
  const [test, setTest] = useState<CandidateTestDetail | null>(null);
  const [answers, setAnswers] = useState<AnswerState>({});
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<SubmissionResult | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (!assignmentId) return;
    getMyAssignmentDetail(Number(assignmentId))
      .then(setTest)
      .catch((err) => setError(err.message));
  }, [assignmentId]);

  const setMcqAnswer = (questionId: number, optionId: number) => {
    setAnswers((prev) => ({ ...prev, [questionId]: { option_id: optionId } }));
  };

  const setTextAnswer = (questionId: number, text: string) => {
    setAnswers((prev) => ({ ...prev, [questionId]: { text_answer: text } }));
  };

  const onSubmit = async () => {
    if (!test) return;
    setSubmitting(true);
    setError(null);
    try {
      const payload = test.questions.map((q) => ({
        question_id: q.id,
        option_id: answers[q.id]?.option_id ?? null,
        text_answer: answers[q.id]?.text_answer ?? null,
      }));
      const res = await submitMyAssignment(test.assignment_id, payload);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not submit test");
    } finally {
      setSubmitting(false);
    }
  };

  if (error && !test) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-black px-4 text-sm text-red-400">
        {error}
      </div>
    );
  }

  if (!test) {
    return <div className="flex min-h-screen items-center justify-center bg-black text-sm text-zinc-400">Loading…</div>;
  }

  if (result) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-black px-4">
        <Card className="w-full max-w-md text-center">
          <CardContent className="flex flex-col items-center gap-4 p-8">
            <CheckCircle2 className="h-12 w-12 text-emerald-500" />
            <h1 className="text-lg font-semibold">Test submitted</h1>
            {result.mcq_total_count !== null && (
              <p className="text-sm text-zinc-400">
                Multiple-choice score: {result.mcq_correct_count}/{result.mcq_total_count}
              </p>
            )}
            <Button onClick={() => navigate("/candidate/home")}>Back to home</Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const answeredCount = Object.keys(answers).length;

  return (
    <div className="min-h-screen bg-black px-4 py-8">
      <div className="mx-auto max-w-2xl">
        <button
          onClick={() => navigate("/candidate/home")}
          className="mb-4 flex items-center gap-1.5 text-sm text-zinc-400 hover:text-white"
        >
          <ArrowLeft className="h-4 w-4" />
          Back
        </button>

        <Card className="mb-6">
          <CardHeader>
            <CardTitle>{test.title}</CardTitle>
            {test.description && <p className="text-sm text-zinc-400">{test.description}</p>}
            <p className="text-xs text-zinc-500">
              {answeredCount}/{test.questions.length} answered
            </p>
          </CardHeader>
        </Card>

        <div className="flex flex-col gap-4">
          {test.questions.map((q, i) => (
            <Card key={q.id}>
              <CardContent className="p-5">
                <p className="mb-3 text-sm font-medium">
                  {i + 1}. {q.prompt}
                </p>
                {q.type === "mcq_single" ? (
                  <div className="flex flex-col gap-2">
                    {q.options.map((o) => (
                      <label
                        key={o.id}
                        className="flex cursor-pointer items-center gap-2 rounded-md border border-zinc-800 px-3 py-2 text-sm hover:border-zinc-600"
                      >
                        <input
                          type="radio"
                          name={`q-${q.id}`}
                          checked={answers[q.id]?.option_id === o.id}
                          onChange={() => setMcqAnswer(q.id, o.id)}
                          className="h-4 w-4 accent-white"
                        />
                        {o.text}
                      </label>
                    ))}
                  </div>
                ) : (
                  <textarea
                    value={answers[q.id]?.text_answer ?? ""}
                    onChange={(e) => setTextAnswer(q.id, e.target.value)}
                    rows={4}
                    className="w-full rounded-md border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm text-white placeholder:text-zinc-500 focus:outline-none focus:ring-1 focus:ring-zinc-500"
                    placeholder="Type your answer..."
                  />
                )}
              </CardContent>
            </Card>
          ))}
        </div>

        {error && <p className="mt-4 text-sm text-red-400">{error}</p>}

        <Button className="mt-6 w-full" size="lg" onClick={onSubmit} disabled={submitting}>
          {submitting ? "Submitting..." : "Submit test"}
        </Button>
      </div>
    </div>
  );
}
