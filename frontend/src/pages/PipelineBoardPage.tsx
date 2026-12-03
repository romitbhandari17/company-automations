import { Mail, Plus, UserPlus } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import {
  createCandidate,
  getPipelineBoard,
  moveCandidateStage,
  type PipelineBoardColumn,
} from "@/api/client";
import { TopNav } from "@/components/TopNav";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/context/AuthContext";
import { cn } from "@/lib/utils";

const STAGE_ACCENT: Record<string, string> = {
  Applied: "bg-zinc-500",
  Screening: "bg-blue-500",
  Interview: "bg-amber-500",
  Offer: "bg-violet-500",
  Hired: "bg-emerald-500",
  Rejected: "bg-red-500",
};

export default function PipelineBoardPage() {
  const [board, setBoard] = useState<PipelineBoardColumn[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [newCandidate, setNewCandidate] = useState({ full_name: "", email: "", password: "" });
  const [submitting, setSubmitting] = useState(false);
  const { logout } = useAuth();
  const navigate = useNavigate();

  const loadBoard = () => {
    getPipelineBoard()
      .then(setBoard)
      .catch((err) => setError(err.message));
  };

  useEffect(() => {
    loadBoard();
  }, []);

  const onAddCandidate = async (e: FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await createCandidate(newCandidate);
      setNewCandidate({ full_name: "", email: "", password: "" });
      setShowForm(false);
      loadBoard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create candidate");
    } finally {
      setSubmitting(false);
    }
  };

  const onMove = async (candidateId: number, stageId: number) => {
    await moveCandidateStage(candidateId, stageId);
    loadBoard();
  };

  const onLogout = () => {
    logout();
    navigate("/tenant/login");
  };

  const totalCandidates = board.reduce((sum, col) => sum + col.candidates.length, 0);

  return (
    <div className="min-h-screen bg-black">
      <TopNav onLogout={onLogout} />

      <main className="mx-auto max-w-6xl px-6 py-8">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight">Candidate Pipeline</h1>
            <p className="text-sm text-zinc-400">{totalCandidates} candidates across the hiring pipeline</p>
          </div>
          <Button onClick={() => setShowForm((v) => !v)}>
            <UserPlus className="h-4 w-4" />
            Add candidate
          </Button>
        </div>

        {showForm && (
          <Card className="mb-6">
            <CardContent className="pt-6">
              <form onSubmit={onAddCandidate} className="flex flex-wrap items-end gap-3">
                <div className="flex-1 min-w-[160px]">
                  <label className="mb-1.5 block text-xs font-medium text-zinc-400">Full name</label>
                  <Input
                    value={newCandidate.full_name}
                    onChange={(e) => setNewCandidate({ ...newCandidate, full_name: e.target.value })}
                    required
                  />
                </div>
                <div className="flex-1 min-w-[180px]">
                  <label className="mb-1.5 block text-xs font-medium text-zinc-400">Email</label>
                  <Input
                    type="email"
                    value={newCandidate.email}
                    onChange={(e) => setNewCandidate({ ...newCandidate, email: e.target.value })}
                    required
                  />
                </div>
                <div className="flex-1 min-w-[160px]">
                  <label className="mb-1.5 block text-xs font-medium text-zinc-400">Temp password</label>
                  <Input
                    type="password"
                    value={newCandidate.password}
                    onChange={(e) => setNewCandidate({ ...newCandidate, password: e.target.value })}
                    required
                  />
                </div>
                <Button type="submit" disabled={submitting}>
                  <Plus className="h-4 w-4" />
                  {submitting ? "Adding..." : "Add"}
                </Button>
              </form>
            </CardContent>
          </Card>
        )}

        {error && <p className="mb-4 text-sm text-red-400">{error}</p>}

        <div className="flex gap-4 overflow-x-auto pb-4 scrollbar-thin">
          {board.map((col) => (
            <div key={col.stage.id} className="w-72 flex-shrink-0">
              <div className="mb-3 flex items-center gap-2 px-1">
                <span className={cn("h-2 w-2 rounded-full", STAGE_ACCENT[col.stage.name] ?? "bg-zinc-500")} />
                <h2 className="text-sm font-semibold">{col.stage.name}</h2>
                <span className="ml-auto rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-400">
                  {col.candidates.length}
                </span>
              </div>

              <div className="flex flex-col gap-2">
                {col.candidates.map((c) => (
                  <Card key={c.id} className="transition-colors hover:border-zinc-700">
                    <CardContent className="p-4">
                      <div className="mb-1 flex h-7 w-7 items-center justify-center rounded-full bg-zinc-800 text-xs font-semibold">
                        {c.full_name.charAt(0).toUpperCase()}
                      </div>
                      <p className="text-sm font-medium">{c.full_name}</p>
                      <p className="mb-3 flex items-center gap-1 text-xs text-zinc-500">
                        <Mail className="h-3 w-3" />
                        {c.email}
                      </p>
                      <select
                        value={col.stage.id}
                        onChange={(e) => onMove(c.id, Number(e.target.value))}
                        className="w-full rounded-md border border-zinc-700 bg-zinc-950 px-2 py-1 text-xs text-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-500"
                      >
                        {board.map((opt) => (
                          <option key={opt.stage.id} value={opt.stage.id}>
                            {opt.stage.name}
                          </option>
                        ))}
                      </select>
                    </CardContent>
                  </Card>
                ))}
                {col.candidates.length === 0 && (
                  <div className="rounded-lg border border-dashed border-zinc-800 p-4 text-center text-xs text-zinc-600">
                    No candidates
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
