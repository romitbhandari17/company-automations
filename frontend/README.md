# Frontend — Interview Screening & Tracking Platform (Phase 1)

React (Vite + TypeScript) minimal UI: tenant admin login, candidate login, candidate pipeline
(Kanban) board, and manual test/question authoring.

## Setup
```bash
cd frontend
npm install
```

`.env` controls the API base URL (defaults to `http://localhost:8000`):
```
VITE_API_BASE_URL=http://localhost:8000
```

## Run
```bash
npm run dev
```
Visit http://localhost:5173 — redirects to `/tenant/login`.

- Tenant admin: login with tenant slug `cloudineer`, `admin@cloudineer.com` / `ChangeMe123!` (from backend seed).
- After login you land on `/pipeline` (Kanban board) and can navigate to `/tests` to author tests/questions.
- Candidates log in separately at `/candidate/login`.
