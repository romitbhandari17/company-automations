import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import TenantLoginPage from "./pages/TenantLoginPage";
import CandidateLoginPage from "./pages/CandidateLoginPage";
import CandidateSignupPage from "./pages/CandidateSignupPage";
import CandidateHomePage from "./pages/CandidateHomePage";
import TakeTestPage from "./pages/TakeTestPage";
import PipelineBoardPage from "./pages/PipelineBoardPage";
import TestsPage from "./pages/TestsPage";

function RequireUserType({ type, children }: { type: "tenant_user" | "candidate"; children: React.ReactNode }) {
  const { userType } = useAuth();
  if (userType !== type) {
    return <Navigate to={type === "tenant_user" ? "/tenant/login" : "/candidate/login"} replace />;
  }
  return <>{children}</>;
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/tenant/login" replace />} />
      <Route path="/tenant/login" element={<TenantLoginPage />} />
      <Route path="/candidate/login" element={<CandidateLoginPage />} />
      <Route path="/candidate/signup" element={<CandidateSignupPage />} />
      <Route
        path="/pipeline"
        element={
          <RequireUserType type="tenant_user">
            <PipelineBoardPage />
          </RequireUserType>
        }
      />
      <Route
        path="/tests"
        element={
          <RequireUserType type="tenant_user">
            <TestsPage />
          </RequireUserType>
        }
      />
      <Route
        path="/candidate/home"
        element={
          <RequireUserType type="candidate">
            <CandidateHomePage />
          </RequireUserType>
        }
      />
      <Route
        path="/candidate/tests/:assignmentId"
        element={
          <RequireUserType type="candidate">
            <TakeTestPage />
          </RequireUserType>
        }
      />
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}
