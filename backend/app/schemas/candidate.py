from pydantic import BaseModel, ConfigDict, EmailStr


class CandidateCreate(BaseModel):
    email: EmailStr
    full_name: str
    phone: str | None = None
    password: str


class CandidateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tenant_id: int
    email: str
    full_name: str
    phone: str | None = None


class CandidateStageUpdate(BaseModel):
    stage_id: int


class PipelineStageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    order_index: int


class PipelineBoardColumn(BaseModel):
    stage: PipelineStageRead
    candidates: list[CandidateRead]
