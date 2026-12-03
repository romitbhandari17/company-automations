from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token, decode_token, hash_password, verify_password
from app.crud import pipeline as pipeline_crud
from app.crud.auth import get_candidate_by_email, get_tenant_by_slug, get_tenant_user_by_email
from app.models.candidate import Candidate
from app.schemas.auth import (
    CandidateLoginRequest,
    CandidateSignupRequest,
    RefreshRequest,
    TenantLoginRequest,
    TokenPair,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/tenant/login", response_model=TokenPair)
def tenant_login(payload: TenantLoginRequest, db: Session = Depends(get_db)):
    tenant = get_tenant_by_slug(db, payload.tenant_slug)
    if not tenant:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid tenant, email, or password")
    user = get_tenant_user_by_email(db, tenant.id, payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid tenant, email, or password")
    return TokenPair(
        access_token=create_access_token(str(user.id), tenant.id, "tenant_user"),
        refresh_token=create_refresh_token(str(user.id), tenant.id, "tenant_user"),
    )


@router.post("/candidate/login", response_model=TokenPair)
def candidate_login(payload: CandidateLoginRequest, db: Session = Depends(get_db)):
    tenant = get_tenant_by_slug(db, payload.tenant_slug)
    if not tenant:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid tenant, email, or password")
    candidate = get_candidate_by_email(db, tenant.id, payload.email)
    if not candidate or not verify_password(payload.password, candidate.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid tenant, email, or password")
    return TokenPair(
        access_token=create_access_token(str(candidate.id), tenant.id, "candidate"),
        refresh_token=create_refresh_token(str(candidate.id), tenant.id, "candidate"),
    )


@router.post("/candidate/signup", response_model=TokenPair, status_code=status.HTTP_201_CREATED)
def candidate_signup(payload: CandidateSignupRequest, db: Session = Depends(get_db)):
    tenant = get_tenant_by_slug(db, payload.tenant_slug)
    if not tenant:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Unknown tenant")
    if get_candidate_by_email(db, tenant.id, payload.email):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")

    candidate = Candidate(
        tenant_id=tenant.id,
        email=payload.email,
        full_name=payload.full_name,
        phone=payload.phone,
        hashed_password=hash_password(payload.password),
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    stages = pipeline_crud.ensure_default_stages(db, tenant.id)
    pipeline_crud.add_candidate_to_pipeline(db, candidate, stages[0])

    return TokenPair(
        access_token=create_access_token(str(candidate.id), tenant.id, "candidate"),
        refresh_token=create_refresh_token(str(candidate.id), tenant.id, "candidate"),
    )


@router.post("/refresh", response_model=TokenPair)
def refresh_token(payload: RefreshRequest):
    data = decode_token(payload.refresh_token)
    if not data or data.get("token_use") != "refresh":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token")
    return TokenPair(
        access_token=create_access_token(data["sub"], data["tenant_id"], data["type"]),
        refresh_token=create_refresh_token(data["sub"], data["tenant_id"], data["type"]),
    )
