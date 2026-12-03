from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.candidate import CandidateRead


class AssignmentCreate(BaseModel):
    candidate_id: int


class AssignedTestSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None


class AssignmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    test_id: int
    candidate_id: int
    status: str
    submitted_at: datetime | None
    mcq_correct_count: int | None
    mcq_total_count: int | None


class AssignmentWithCandidate(AssignmentRead):
    candidate: CandidateRead


class AssignmentWithTest(AssignmentRead):
    test: AssignedTestSummary


# --- Candidate-facing: taking a test (options must never leak is_correct) ---


class CandidateQuestionOptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str


class CandidateQuestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    prompt: str
    type: str
    order_index: int
    options: list[CandidateQuestionOptionRead] = Field(default_factory=list)


class CandidateTestDetail(BaseModel):
    assignment_id: int
    status: str
    test_id: int
    title: str
    description: str | None
    questions: list[CandidateQuestionRead]


class AnswerSubmit(BaseModel):
    question_id: int
    option_id: int | None = None
    text_answer: str | None = None


class SubmissionRequest(BaseModel):
    answers: list[AnswerSubmit]


class SubmissionResult(BaseModel):
    assignment_id: int
    status: str
    mcq_correct_count: int | None
    mcq_total_count: int | None
