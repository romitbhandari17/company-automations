# Interview Screening & Tracking Platform — Architecture (Phase 1)

## Goal (Phase 1 scope)
A multi-tenant platform where a **tenant** (company, e.g. Cloudineer) can:
- Log in as a tenant admin.
- Create **Tests** with manually authored **Questions** (MCQ single-correct or free-text).
- Track **Candidates** through a hiring **pipeline** (Kanban-style stages).

A **candidate** belongs to exactly one tenant, can log in, and (in a later phase) takes an assigned test with camera on. Camera/proctoring and AI question generation are explicitly **out of scope** for this phase.

## Tech Stack
- **Backend**: Python, FastAPI, SQLAlchemy 2.0, Alembic (migrations), Pydantic v2.
- **Auth**: JWT (access + refresh), separate login endpoints/token types for Tenant Admins vs Candidates. Passwords hashed with bcrypt (passlib).
- **DB**: PostgreSQL in production; SQLAlchemy supports SQLite for local dev convenience (`DATABASE_URL` env var).
- **Frontend**: React (Vite) + React Router. Minimal styling for now.
- **Multi-tenancy**: Single shared database; every tenant-scoped table carries a `tenant_id` foreign key. All queries are filtered by the authenticated user's `tenant_id` (enforced in API layer, never trusted from client input).

## Core Entities

| Entity | Description |
|---|---|
| `Tenant` | A company/org, e.g. "Cloudineer". Has a unique slug. |
| `TenantUser` | An admin/recruiter belonging to a tenant. Logs in via tenant login. Roles: `admin` (more roles later). |
| `Candidate` | A person belonging to a tenant. Logs in via candidate login. Created by tenant admin (invite) or self-registers against a tenant. |
| `PipelineStage` | Ordered stages per tenant, default: `applied → screening → interview → offer → hired` / `rejected`. Tenant-configurable later; seeded with defaults for now. |
| `CandidatePipelineEntry` | Join of Candidate ↔ current PipelineStage (+ history) — this is "the tracker". |
| `Test` | A set of questions created by a tenant admin. Has title, description, status (draft/published). |
| `Question` | Belongs to a Test. `type`: `mcq_single` or `text`. Has prompt, order index. |
| `QuestionOption` | Belongs to an `mcq_single` Question. Has text + `is_correct` flag. |
| `TestAssignment` | Links a Candidate to a Test (assigned by admin), with status (`assigned/in_progress/submitted`). (Scaffolded now; actual test-taking flow is Phase 2.) |

## Auth Flow
- `POST /api/auth/tenant/login` — tenant admin email+password → JWT with `{sub, tenant_id, type: "tenant_user"}`.
- `POST /api/auth/candidate/login` — candidate email+password → JWT with `{sub, tenant_id, type: "candidate"}`.
- `POST /api/auth/refresh` — exchange refresh token for new access token.
- All protected routes require `Authorization: Bearer <token>`; a FastAPI dependency decodes the token, loads the current user, and injects `tenant_id` used to scope every DB query.
- Tenant admin token and candidate token are distinct — a candidate token cannot call admin-only routes and vice versa (enforced via `type` claim + route dependency).

## API Surface (Phase 1)
```
POST   /api/auth/tenant/login
POST   /api/auth/candidate/login
POST   /api/auth/refresh

GET    /api/tenants/me                      (tenant admin: tenant profile)

POST   /api/candidates                      (admin: create candidate, adds to pipeline at first stage)
GET    /api/candidates                      (admin: list candidates for tenant)
GET    /api/candidates/{id}
PATCH  /api/candidates/{id}/stage           (admin: move candidate to a pipeline stage — the Kanban drag/drop action)
GET    /api/candidates/me                   (candidate: own profile)

GET    /api/pipeline/board                  (admin: candidates grouped by stage — Kanban board data)
GET    /api/pipeline/stages                 (admin: list stages for tenant)

POST   /api/tests                          (admin: create test, draft)
GET    /api/tests                          (admin: list tests)
GET    /api/tests/{id}                     (admin: test + questions)
PATCH  /api/tests/{id}                     (admin: update/publish)
POST   /api/tests/{id}/questions            (admin: add question, mcq_single or text)
PATCH  /api/questions/{id}                  (admin: edit question/options)
DELETE /api/questions/{id}
```

## Folder Structure
```
backend/
  app/
    core/        # config, security (JWT/hashing), database session
    models/       # SQLAlchemy ORM models
    schemas/      # Pydantic request/response models
    api/routes/    # FastAPI routers
    crud/          # DB access functions
    main.py        # app factory, router registration
    seed.py        # seeds Cloudineer tenant + first admin
  alembic/
  requirements.txt
frontend/
  src/
    pages/         # TenantLogin, CandidateLogin, PipelineBoard, Tests
    api/           # fetch client
    App.tsx
```

## Pipeline (Tracking) Model
Default stages seeded per tenant on creation: `Applied, Screening, Interview, Offer, Hired, Rejected`.
Moving a candidate calls `PATCH /candidates/{id}/stage` which updates `CandidatePipelineEntry.stage_id` and appends a row to a stage-history table (audit trail) — gives a simple Kanban board (`GET /pipeline/board`) grouping candidates by stage.

## Phase Boundaries
**In Phase 1 (this build):**
- Tenant admin login/seed (Cloudineer).
- Candidate login (seeded manually for now; admin-created).
- Manual test + MCQ-single/text question CRUD.
- Candidate pipeline tracking (Kanban stages).

**Explicitly deferred:**
- Candidate actually taking a test + submitting answers + scoring.
- Camera/proctoring during interview.
- AI-generated questions.
- Candidate self-registration / invite emails.
- Role-based permissions beyond a single `admin` role.
