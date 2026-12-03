from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin, utcnow

DEFAULT_STAGES = ["Applied", "Screening", "Interview", "Offer", "Hired", "Rejected"]


class PipelineStage(Base, TimestampMixin):
    """An ordered, tenant-scoped Kanban column, e.g. Applied -> Screening -> Interview -> Offer -> Hired."""

    __tablename__ = "pipeline_stages"
    __table_args__ = (UniqueConstraint("tenant_id", "name", name="uq_stage_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    tenant: Mapped["Tenant"] = relationship(back_populates="stages")


class CandidatePipelineEntry(Base, TimestampMixin):
    """Tracks a candidate's current stage in the hiring pipeline for their tenant."""

    __tablename__ = "candidate_pipeline_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id"), nullable=False, unique=True, index=True
    )
    stage_id: Mapped[int] = mapped_column(ForeignKey("pipeline_stages.id"), nullable=False, index=True)

    candidate: Mapped["Candidate"] = relationship(back_populates="pipeline_entry")
    stage: Mapped["PipelineStage"] = relationship()


class PipelineStageHistory(Base):
    """Audit trail of stage transitions for a candidate."""

    __tablename__ = "pipeline_stage_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidates.id"), nullable=False, index=True)
    from_stage_id: Mapped[int | None] = mapped_column(ForeignKey("pipeline_stages.id"), nullable=True)
    to_stage_id: Mapped[int] = mapped_column(ForeignKey("pipeline_stages.id"), nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
