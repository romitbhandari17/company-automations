from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate, get_current_tenant_user
from app.core.database import get_db
from app.core.security import hash_password
from app.crud import pipeline as pipeline_crud
from app.crud.auth import get_candidate_by_email
from app.models.candidate import Candidate
from app.models.tenant_user import TenantUser
from app.schemas.candidate import CandidateCreate, CandidateRead, CandidateStageUpdate

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


@router.post("", response_model=CandidateRead, status_code=status.HTTP_201_CREATED)
def create_candidate(
    payload: CandidateCreate,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    if get_candidate_by_email(db, current_user.tenant_id, payload.email):
        raise HTTPException(status.HTTP_409_CONFLICT, "Candidate with this email already exists")
    candidate = Candidate(
        tenant_id=current_user.tenant_id,
        email=payload.email,
        full_name=payload.full_name,
        phone=payload.phone,
        hashed_password=hash_password(payload.password),
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    stages = pipeline_crud.ensure_default_stages(db, current_user.tenant_id)
    pipeline_crud.add_candidate_to_pipeline(db, candidate, stages[0])
    return candidate


@router.get("", response_model=list[CandidateRead])
def list_candidates(
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    return pipeline_crud.get_candidates_by_tenant(db, current_user.tenant_id)


@router.get("/me", response_model=CandidateRead)
def read_my_candidate_profile(current_candidate: Candidate = Depends(get_current_candidate)):
    return current_candidate


@router.get("/{candidate_id}", response_model=CandidateRead)
def get_candidate(
    candidate_id: int,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    candidate = db.get(Candidate, candidate_id)
    if not candidate or candidate.tenant_id != current_user.tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Candidate not found")
    return candidate


@router.patch("/{candidate_id}/stage", response_model=CandidateRead)
def update_candidate_stage(
    candidate_id: int,
    payload: CandidateStageUpdate,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    candidate = db.get(Candidate, candidate_id)
    if not candidate or candidate.tenant_id != current_user.tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Candidate not found")
    stage = pipeline_crud.get_stage(db, current_user.tenant_id, payload.stage_id)
    if not stage:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Pipeline stage not found")
    if not candidate.pipeline_entry:
        pipeline_crud.add_candidate_to_pipeline(db, candidate, stage)
    else:
        pipeline_crud.move_candidate_stage(db, candidate.pipeline_entry, stage)
    db.refresh(candidate)
    return candidate
