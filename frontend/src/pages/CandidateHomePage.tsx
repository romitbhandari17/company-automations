import { CheckCircle2, Clock, LogOut, Mail, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { getMyAssignments, getMyCandidateProfile, type AssignmentWithTest, type Candidate } from "@/api/client";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/context/AuthContext";

export default function CandidateHomePage() {
  const [profile, setProfile] = useState<Candidate | null>(null);
  const [assignments, setAssignments] = useState<AssignmentWithTest[]>([]);
  const [error, setError] = useState<string | null>(null);
  const { logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    getMyCandidateProfile()
      .then(setProfile)
      .catch((err) => setError(err.message));
    getMyAssignments()
      .then(setAssignments)
      .catch((err) => setError(err.message));
  }, []);

  const onLogout = () => {
    logout();
    navigate("/candidate/login");
  };

  return (
    <div className="min-h-screen bg-[radial-gradient(ellipse_at_top,_#1a1a1d_0%,_#0a0a0a_60%)] px-4 py-10">
      <div className="mx-auto max-w-2xl">
        <div className="mb-6 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white text-black">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-semibold">Welcome{profile ? `, ${profile.full_name}` : ""}</h1>
              {profile && (
                <p className="flex items-center gap-1.5 text-xs text-zinc-400">
                  <Mail className="h-3 w-3" />
                  {profile.email}
                </p>
              )}
            </div>
          </div>
          <Button variant="outline" size="sm" onClick={onLogout}>
            <LogOut className="h-4 w-4" />
            Log out
          </Button>
        </div>

        {error && <p className="mb-4 text-sm text-red-400">{error}</p>}

        <h2 className="mb-3 text-sm font-semibold text-zinc-300">Your tests</h2>
        <div className="flex flex-col gap-3">
          {assignments.map((a) => (
            <Card key={a.id}>
              <CardHeader className="flex-row items-center justify-between space-y-0 p-5">
                <div>
                  <CardTitle className="text-base">{a.test.title}</CardTitle>
                  {a.test.description && <p className="mt-1 text-sm text-zinc-400">{a.test.description}</p>}
                </div>
                {a.status === "submitted" ? (
                  <Badge variant="success">
                    <CheckCircle2 className="mr-1 h-3 w-3" />
                    Submitted
                  </Badge>
                ) : (
                  <Badge variant="warning">
                    <Clock className="mr-1 h-3 w-3" />
                    Pending
                  </Badge>
                )}
              </CardHeader>
              {a.status !== "submitted" ? (
                <CardContent className="pt-0">
                  <Button onClick={() => navigate(`/candidate/tests/${a.id}`)}>Start test</Button>
                </CardContent>
              ) : (
                a.mcq_total_count !== null && (
                  <CardContent className="pt-0 text-sm text-zinc-400">
                    Score: {a.mcq_correct_count}/{a.mcq_total_count} (multiple-choice questions)
                  </CardContent>
                )
              )}
            </Card>
          ))}
          {assignments.length === 0 && (
            <Card>
              <CardContent className="p-6 text-sm text-zinc-400">
                No tests have been assigned to you yet — check back soon.
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
