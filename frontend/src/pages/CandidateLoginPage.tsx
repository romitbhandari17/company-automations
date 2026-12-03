import { UserRound } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { candidateLogin } from "@/api/client";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/context/AuthContext";

export default function CandidateLoginPage() {
  const [tenantSlug, setTenantSlug] = useState("cloudineer");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const tokens = await candidateLogin(tenantSlug, email, password);
      login(tokens, "candidate");
      navigate("/candidate/home");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[radial-gradient(ellipse_at_top,_#1a1a1d_0%,_#0a0a0a_60%)] px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 flex flex-col items-center gap-2 text-center">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white text-black">
            <UserRound className="h-5 w-5" />
          </div>
          <h1 className="text-xl font-semibold">Candidate Login</h1>
          <p className="text-sm text-zinc-400">Track your application and upcoming tests</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Sign in</CardTitle>
            <CardDescription>Use the credentials provided by your recruiter</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={onSubmit} className="flex flex-col gap-4">
              <div>
                <Label htmlFor="tenant-slug">Tenant slug</Label>
                <Input id="tenant-slug" value={tenantSlug} onChange={(e) => setTenantSlug(e.target.value)} required />
              </div>
              <div>
                <Label htmlFor="email">Email</Label>
                <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
              </div>
              <div>
                <Label htmlFor="password">Password</Label>
                <Input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>
              {error && <p className="text-sm text-red-400">{error}</p>}
              <Button type="submit" className="mt-1 w-full" disabled={loading}>
                {loading ? "Signing in..." : "Sign in"}
              </Button>
            </form>
          </CardContent>
        </Card>

        <p className="mt-6 text-center text-sm text-zinc-500">
          No account?{" "}
          <Link to="/candidate/signup" className="text-zinc-300 underline underline-offset-4 hover:text-white">
            Sign up
          </Link>
          {" · "}
          <Link to="/tenant/login" className="text-zinc-300 underline underline-offset-4 hover:text-white">
            Recruiter login
          </Link>
        </p>
      </div>
    </div>
  );
}
