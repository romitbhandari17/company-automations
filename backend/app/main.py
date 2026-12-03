from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, candidate_tests, candidates, pipeline, tenants, tests
from app.core.database import Base, engine
from app.models import *  # noqa: F401,F403 - ensure models are registered before create_all

app = FastAPI(title="Interview Screening & Tracking Platform", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


app.include_router(auth.router)
app.include_router(tenants.router)
app.include_router(candidates.router)
app.include_router(pipeline.router)
app.include_router(tests.router)
app.include_router(candidate_tests.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
