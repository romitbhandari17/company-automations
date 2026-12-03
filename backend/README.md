# Backend — Interview Screening & Tracking Platform (Phase 1)

FastAPI + SQLAlchemy backend. See `/ARCHITECTURE.md` at the repo root for the full design.

## Setup
```bash
cd backend
python3.13 -m venv .venv      # Python 3.13 recommended (3.14 lacks some wheels as of writing)
source .venv/bin/activate
pip install -r requirements.txt
pip install email-validator   # required by Pydantic EmailStr
```

## Database
Defaults to a local SQLite file (`interview_platform.db`) — zero setup needed for dev.
For Postgres in production, set `DATABASE_URL` (e.g. in a `.env` file) and additionally
`pip install psycopg2-binary`:
```
DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/dbname
```

## Seed the first tenant (Cloudineer)
```bash
python -m app.seed
```
Creates tenant `cloudineer` and admin `admin@cloudineer.com` / `ChangeMe123!` (change this in production).

## Run
```bash
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## Auth
- `POST /api/auth/tenant/login` — body: `{tenant_slug, email, password}`
- `POST /api/auth/candidate/login` — body: `{tenant_slug, email, password}`
- Use the returned `access_token` as `Authorization: Bearer <token>` on subsequent requests.
