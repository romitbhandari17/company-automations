from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.models.pipeline import (
    DEFAULT_STAGES,
    CandidatePipelineEntry,
    PipelineStage,
    PipelineStageHistory,
)


def ensure_default_stages(db: Session, tenant_id: int) -> list[PipelineStage]:
    existing = db.scalars(select(PipelineStage).where(PipelineStage.tenant_id == tenant_id)).all()
    if existing:
        return list(existing)
    stages = [
        PipelineStage(tenant_id=tenant_id, name=name, order_index=i)
        for i, name in enumerate(DEFAULT_STAGES)
    ]
    db.add_all(stages)
    db.commit()
    for stage in stages:
        db.refresh(stage)
    return stages


def get_stages(db: Session, tenant_id: int) -> list[PipelineStage]:
    stmt = select(PipelineStage).where(PipelineStage.tenant_id == tenant_id).order_by(PipelineStage.order_index)
    return list(db.scalars(stmt))


def get_stage(db: Session, tenant_id: int, stage_id: int) -> PipelineStage | None:
    stmt = select(PipelineStage).where(PipelineStage.tenant_id == tenant_id, PipelineStage.id == stage_id)
    return db.scalar(stmt)


def add_candidate_to_pipeline(db: Session, candidate: Candidate, stage: PipelineStage) -> CandidatePipelineEntry:
    entry = CandidatePipelineEntry(candidate_id=candidate.id, stage_id=stage.id)
    db.add(entry)
    db.add(PipelineStageHistory(candidate_id=candidate.id, from_stage_id=None, to_stage_id=stage.id))
    db.commit()
    db.refresh(entry)
    return entry


def move_candidate_stage(
    db: Session, entry: CandidatePipelineEntry, new_stage: PipelineStage
) -> CandidatePipelineEntry:
    old_stage_id = entry.stage_id
    entry.stage_id = new_stage.id
    db.add(PipelineStageHistory(candidate_id=entry.candidate_id, from_stage_id=old_stage_id, to_stage_id=new_stage.id))
    db.commit()
    db.refresh(entry)
    return entry


def get_candidates_by_tenant(db: Session, tenant_id: int) -> list[Candidate]:
    stmt = select(Candidate).where(Candidate.tenant_id == tenant_id)
    return list(db.scalars(stmt))
