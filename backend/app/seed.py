"""Seed script: creates the Cloudineer tenant, a first tenant admin, and default pipeline stages.

Usage:
    cd backend && python -m app.seed
"""
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.crud.auth import get_tenant_by_slug, get_tenant_user_by_email
from app.crud.pipeline import ensure_default_stages
from app.models.tenant import Tenant
from app.models.tenant_user import TenantUser

CLOUDINEER_SLUG = "cloudineer"
ADMIN_EMAIL = "admin@cloudineer.com"
ADMIN_PASSWORD = "ChangeMe123!"


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        tenant = get_tenant_by_slug(db, CLOUDINEER_SLUG)
        if not tenant:
            tenant = Tenant(name="Cloudineer", slug=CLOUDINEER_SLUG)
            db.add(tenant)
            db.commit()
            db.refresh(tenant)
            print(f"Created tenant: {tenant.name} ({tenant.slug})")
        else:
            print(f"Tenant already exists: {tenant.name} ({tenant.slug})")

        admin = get_tenant_user_by_email(db, tenant.id, ADMIN_EMAIL)
        if not admin:
            admin = TenantUser(
                tenant_id=tenant.id,
                email=ADMIN_EMAIL,
                full_name="Cloudineer Admin",
                hashed_password=hash_password(ADMIN_PASSWORD),
                role="admin",
            )
            db.add(admin)
            db.commit()
            print(f"Created tenant admin: {admin.email} / password: {ADMIN_PASSWORD}")
        else:
            print(f"Tenant admin already exists: {admin.email}")

        stages = ensure_default_stages(db, tenant.id)
        print(f"Pipeline stages: {[s.name for s in stages]}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
