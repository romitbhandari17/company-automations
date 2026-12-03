from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_tenant_user
from app.core.database import get_db
from app.models.tenant_user import TenantUser
from app.schemas.tenant import TenantRead

router = APIRouter(prefix="/api/tenants", tags=["tenants"])


@router.get("/me", response_model=TenantRead)
def read_my_tenant(
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    return current_user.tenant
