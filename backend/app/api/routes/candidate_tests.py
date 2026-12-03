from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.crud import assignment as assignment_crud
from app.models.assignment import ASSIGNMENT_STATUS_SUBMITTED
from app.models.candidate import Candidate
from app.schemas.assignment import (
    AssignmentWithTest,
    CandidateQuestionRead,
    CandidateTestDetail,
    SubmissionRequest,
    SubmissionResult,
)

router = APIRouter(prefix="/api/candidate", tags=["candidate-tests"])


@router.get("/assignments", response_model=list[AssignmentWithTest])
def list_my_assignments(
    current_candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
):
    return assignment_crud.get_assignments_for_candidate(db, current_candidate.id)


@router.get("/assignments/{assignment_id}", response_model=CandidateTestDetail)
def get_my_assignment(
    assignment_id: int,
    current_candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
):
    assignment = assignment_crud.get_assignment_for_candidate(db, current_candidate.id, assignment_id)
    if not assignment:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Assignment not found")

    questions = sorted(assignment.test.questions, key=lambda q: q.order_index)
    return CandidateTestDetail(
        assignment_id=assignment.id,
        status=assignment.status,
        test_id=assignment.test.id,
        title=assignment.test.title,
        description=assignment.test.description,
        questions=[CandidateQuestionRead.model_validate(q) for q in questions],
    )


@router.post("/assignments/{assignment_id}/submit", response_model=SubmissionResult)
def submit_my_assignment(
    assignment_id: int,
    payload: SubmissionRequest,
    current_candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
):
    assignment = assignment_crud.get_assignment_for_candidate(db, current_candidate.id, assignment_id)
    if not assignment:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Assignment not found")
    if assignment.status == ASSIGNMENT_STATUS_SUBMITTED:
        raise HTTPException(status.HTTP_409_CONFLICT, "This test has already been submitted")

    assignment = assignment_crud.submit_assignment(db, assignment, payload.answers)
    return SubmissionResult(
        assignment_id=assignment.id,
        status=assignment.status,
        mcq_correct_count=assignment.mcq_correct_count,
        mcq_total_count=assignment.mcq_total_count,
    )
