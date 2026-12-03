from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin


class Tenant(Base, TimestampMixin):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)

    users: Mapped[list["TenantUser"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")
    candidates: Mapped[list["Candidate"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")
    stages: Mapped[list["PipelineStage"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")
    tests: Mapped[list["Test"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")
