from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_tenant_user
from app.core.database import get_db
from app.crud import assignment as assignment_crud
from app.crud import test as test_crud
from app.models.candidate import Candidate
from app.models.tenant_user import TenantUser
from app.schemas.assignment import AssignmentCreate, AssignmentRead, AssignmentWithCandidate
from app.schemas.test import (
    QuestionCreate,
    QuestionRead,
    TestCreate,
    TestRead,
    TestSummary,
    TestUpdate,
)

router = APIRouter(prefix="/api/tests", tags=["tests"])


def _get_owned_test(db: Session, tenant_id: int, test_id: int):
    test = test_crud.get_test(db, tenant_id, test_id)
    if not test:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Test not found")
    return test


@router.post("", response_model=TestRead, status_code=status.HTTP_201_CREATED)
def create_test(
    payload: TestCreate,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    test = test_crud.create_test(db, current_user.tenant_id, payload)
    return test_crud.get_test(db, current_user.tenant_id, test.id)


@router.get("", response_model=list[TestSummary])
def list_tests(
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    return test_crud.get_tests(db, current_user.tenant_id)


@router.get("/{test_id}", response_model=TestRead)
def get_test(
    test_id: int,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    return _get_owned_test(db, current_user.tenant_id, test_id)


@router.patch("/{test_id}", response_model=TestRead)
def update_test(
    test_id: int,
    payload: TestUpdate,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    test = _get_owned_test(db, current_user.tenant_id, test_id)
    test_crud.update_test(db, test, payload)
    return test_crud.get_test(db, current_user.tenant_id, test_id)


@router.post("/{test_id}/questions", response_model=QuestionRead, status_code=status.HTTP_201_CREATED)
def add_question(
    test_id: int,
    payload: QuestionCreate,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    test = _get_owned_test(db, current_user.tenant_id, test_id)
    return test_crud.add_question(db, test, payload)


@router.delete("/{test_id}/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    test_id: int,
    question_id: int,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    _get_owned_test(db, current_user.tenant_id, test_id)
    question = test_crud.get_question(db, test_id, question_id)
    if not question:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Question not found")
    test_crud.delete_question(db, question)


@router.post("/{test_id}/assign", response_model=AssignmentRead, status_code=status.HTTP_201_CREATED)
def assign_test_to_candidate(
    test_id: int,
    payload: AssignmentCreate,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    test = _get_owned_test(db, current_user.tenant_id, test_id)
    if test.status != "published":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only published tests can be assigned")

    candidate = db.get(Candidate, payload.candidate_id)
    if not candidate or candidate.tenant_id != current_user.tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Candidate not found")

    if assignment_crud.get_assignment_for_test_candidate(db, test_id, candidate.id):
        raise HTTPException(status.HTTP_409_CONFLICT, "This test is already assigned to this candidate")

    return assignment_crud.create_assignment(db, current_user.tenant_id, test_id, candidate.id)


@router.get("/{test_id}/assignments", response_model=list[AssignmentWithCandidate])
def list_test_assignments(
    test_id: int,
    current_user: TenantUser = Depends(get_current_tenant_user),
    db: Session = Depends(get_db),
):
    _get_owned_test(db, current_user.tenant_id, test_id)
    return assignment_crud.get_assignments_for_test(db, current_user.tenant_id, test_id)
