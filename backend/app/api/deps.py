from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.candidate import Candidate
from app.models.tenant_user import TenantUser

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/tenant/login", auto_error=False)


def _decode_access_token(token: str | None) -> dict:
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    payload = decode_token(token)
    if not payload or payload.get("token_use") != "access":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    return payload


def get_current_tenant_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> TenantUser:
    payload = _decode_access_token(token)
    if payload.get("type") != "tenant_user":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Tenant admin token required")
    user = db.get(TenantUser, int(payload["sub"]))
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return user


def get_current_candidate(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Candidate:
    payload = _decode_access_token(token)
    if payload.get("type") != "candidate":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Candidate token required")
    candidate = db.get(Candidate, int(payload["sub"]))
    if not candidate:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Candidate not found")
    return candidate
