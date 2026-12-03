from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.models.tenant import Tenant
from app.models.tenant_user import TenantUser


def get_tenant_by_slug(db: Session, slug: str) -> Tenant | None:
    return db.scalar(select(Tenant).where(Tenant.slug == slug))


def get_tenant_user_by_email(db: Session, tenant_id: int, email: str) -> TenantUser | None:
    stmt = select(TenantUser).where(TenantUser.tenant_id == tenant_id, TenantUser.email == email)
    return db.scalar(stmt)


def get_candidate_by_email(db: Session, tenant_id: int, email: str) -> Candidate | None:
    stmt = select(Candidate).where(Candidate.tenant_id == tenant_id, Candidate.email == email)
    return db.scalar(stmt)
