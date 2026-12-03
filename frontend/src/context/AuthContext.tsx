import { createContext, useContext, useState, type ReactNode } from "react";
import type { UserType } from "../api/client";

interface AuthState {
  userType: UserType | null;
  login: (tokens: { access_token: string; refresh_token: string }, userType: UserType) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthState | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [userType, setUserType] = useState<UserType | null>(
    (localStorage.getItem("user_type") as UserType | null) ?? null
  );

  const login = (tokens: { access_token: string; refresh_token: string }, type: UserType) => {
    localStorage.setItem("access_token", tokens.access_token);
    localStorage.setItem("refresh_token", tokens.refresh_token);
    localStorage.setItem("user_type", type);
    setUserType(type);
  };

  const logout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user_type");
    setUserType(null);
  };

  return <AuthContext.Provider value={{ userType, login, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
