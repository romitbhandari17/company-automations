from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_tenant_user
from app.core.database import get_db
from app.crud import pipeline as pipeline_crud
from app.models.tenant_user import TenantUser
from app.schemas.candidate import PipelineBoardColumn, PipelineStageRead

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])


@router.get("/stages", response_model=list[PipelineStageRead])
def list_stages(
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    return pipeline_crud.ensure_default_stages(db, current_user.tenant_id)


@router.get("/board", response_model=list[PipelineBoardColumn])
def get_board(
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    stages = pipeline_crud.ensure_default_stages(db, current_user.tenant_id)
    candidates = pipeline_crud.get_candidates_by_tenant(db, current_user.tenant_id)

    by_stage: dict[int, list] = {stage.id: [] for stage in stages}
    for candidate in candidates:
        if candidate.pipeline_entry and candidate.pipeline_entry.stage_id in by_stage:
            by_stage[candidate.pipeline_entry.stage_id].append(candidate)

    return [
        PipelineBoardColumn(stage=stage, candidates=by_stage[stage.id])
        for stage in stages
    ]
