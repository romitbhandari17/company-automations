const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export type UserType = "tenant_user" | "candidate";

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem("access_token");
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed: ${res.status}`);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export function tenantLogin(tenant_slug: string, email: string, password: string) {
  return request<TokenPair>("/api/auth/tenant/login", {
    method: "POST",
    body: JSON.stringify({ tenant_slug, email, password }),
  });
}

export function candidateLogin(tenant_slug: string, email: string, password: string) {
  return request<TokenPair>("/api/auth/candidate/login", {
    method: "POST",
    body: JSON.stringify({ tenant_slug, email, password }),
  });
}

export function candidateSignup(data: {
  tenant_slug: string;
  email: string;
  full_name: string;
  password: string;
  phone?: string;
}) {
  return request<TokenPair>("/api/auth/candidate/signup", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export interface Candidate {
  id: number;
  tenant_id: number;
  email: string;
  full_name: string;
  phone: string | null;
}

export interface PipelineStage {
  id: number;
  name: string;
  order_index: number;
}

export interface PipelineBoardColumn {
  stage: PipelineStage;
  candidates: Candidate[];
}

export function getPipelineBoard() {
  return request<PipelineBoardColumn[]>("/api/pipeline/board");
}

export function getStages() {
  return request<PipelineStage[]>("/api/pipeline/stages");
}

export function moveCandidateStage(candidateId: number, stageId: number) {
  return request<Candidate>(`/api/candidates/${candidateId}/stage`, {
    method: "PATCH",
    body: JSON.stringify({ stage_id: stageId }),
  });
}

export function createCandidate(data: {
  email: string;
  full_name: string;
  password: string;
  phone?: string;
}) {
  return request<Candidate>("/api/candidates", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function getCandidates() {
  return request<Candidate[]>("/api/candidates");
}

export interface QuestionOption {
  text: string;
  is_correct: boolean;
}

export interface Question {
  id: number;
  prompt: string;
  type: "mcq_single" | "text";
  order_index: number;
  options: (QuestionOption & { id: number; order_index: number })[];
}

export interface TestSummary {
  id: number;
  title: string;
  status: string;
}

export interface TestDetail extends TestSummary {
  description: string | null;
  questions: Question[];
}

export function getTests() {
  return request<TestSummary[]>("/api/tests");
}

export function getTest(id: number) {
  return request<TestDetail>(`/api/tests/${id}`);
}

export function createTest(title: string, description?: string) {
  return request<TestDetail>("/api/tests", {
    method: "POST",
    body: JSON.stringify({ title, description }),
  });
}

export function updateTestStatus(id: number, status: "draft" | "published") {
  return request<TestDetail>(`/api/tests/${id}`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

export function addQuestion(
  testId: number,
  data: { prompt: string; type: "mcq_single" | "text"; options: QuestionOption[] }
) {
  return request<Question>(`/api/tests/${testId}/questions`, {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function getMyCandidateProfile() {
  return request<Candidate>("/api/candidates/me");
}

export function getMyTenant() {
  return request<{ id: number; name: string; slug: string }>("/api/tenants/me");
}

// --- Test assignments ---

export interface Assignment {
  id: number;
  test_id: number;
  candidate_id: number;
  status: "assigned" | "submitted";
  submitted_at: string | null;
  mcq_correct_count: number | null;
  mcq_total_count: number | null;
}

export interface AssignmentWithCandidate extends Assignment {
  candidate: Candidate;
}

export interface AssignmentWithTest extends Assignment {
  test: { id: number; title: string; description: string | null };
}

export interface CandidateQuestion {
  id: number;
  prompt: string;
  type: "mcq_single" | "text";
  order_index: number;
  options: { id: number; text: string }[];
}

export interface CandidateTestDetail {
  assignment_id: number;
  status: "assigned" | "submitted";
  test_id: number;
  title: string;
  description: string | null;
  questions: CandidateQuestion[];
}

export interface SubmissionResult {
  assignment_id: number;
  status: string;
  mcq_correct_count: number | null;
  mcq_total_count: number | null;
}

export function assignTestToCandidate(testId: number, candidateId: number) {
  return request<Assignment>(`/api/tests/${testId}/assign`, {
    method: "POST",
    body: JSON.stringify({ candidate_id: candidateId }),
  });
}

export function getTestAssignments(testId: number) {
  return request<AssignmentWithCandidate[]>(`/api/tests/${testId}/assignments`);
}

export function getMyAssignments() {
  return request<AssignmentWithTest[]>("/api/candidate/assignments");
}

export function getMyAssignmentDetail(assignmentId: number) {
  return request<CandidateTestDetail>(`/api/candidate/assignments/${assignmentId}`);
}

export function submitMyAssignment(
  assignmentId: number,
  answers: { question_id: number; option_id?: number | null; text_answer?: string | null }[]
) {
  return request<SubmissionResult>(`/api/candidate/assignments/${assignmentId}/submit`, {
    method: "POST",
    body: JSON.stringify({ answers }),
  });
}
