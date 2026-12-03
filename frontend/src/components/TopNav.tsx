import { LogOut } from "lucide-react";
import { Link, useLocation } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export function TopNav({ onLogout }: { onLogout: () => void }) {
  const { pathname } = useLocation();

  const navLinkClass = (path: string) =>
    cn(
      "text-sm font-medium transition-colors",
      pathname === path ? "text-white" : "text-zinc-400 hover:text-white"
    );

  return (
    <header className="sticky top-0 z-10 border-b border-zinc-800 bg-black/60 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-3">
        <div className="flex items-center gap-8">
          <span className="font-semibold tracking-tight">Cloudineer ATS</span>
          <nav className="flex items-center gap-6">
            <Link to="/pipeline" className={navLinkClass("/pipeline")}>
              Pipeline
            </Link>
            <Link to="/tests" className={navLinkClass("/tests")}>
              Tests
            </Link>
          </nav>
        </div>
        <Button variant="ghost" size="sm" onClick={onLogout}>
          <LogOut className="h-4 w-4" />
          Log out
        </Button>
      </div>
    </header>
  );
}
