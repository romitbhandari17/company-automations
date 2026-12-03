from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.assignment import (
    ASSIGNMENT_STATUS_ASSIGNED,
    ASSIGNMENT_STATUS_SUBMITTED,
    TestAnswer,
    TestAssignment,
)
from app.models.mixins import utcnow
from app.models.test import Question, Test
from app.schemas.assignment import AnswerSubmit


def create_assignment(db: Session, tenant_id: int, test_id: int, candidate_id: int) -> TestAssignment:
    assignment = TestAssignment(tenant_id=tenant_id, test_id=test_id, candidate_id=candidate_id)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def get_assignment_for_test_candidate(db: Session, test_id: int, candidate_id: int) -> TestAssignment | None:
    stmt = select(TestAssignment).where(
        TestAssignment.test_id == test_id, TestAssignment.candidate_id == candidate_id
    )
    return db.scalar(stmt)


def get_assignments_for_test(db: Session, tenant_id: int, test_id: int) -> list[TestAssignment]:
    stmt = (
        select(TestAssignment)
        .options(selectinload(TestAssignment.candidate))
        .where(TestAssignment.tenant_id == tenant_id, TestAssignment.test_id == test_id)
    )
    return list(db.scalars(stmt))


def get_assignments_for_candidate(db: Session, candidate_id: int) -> list[TestAssignment]:
    stmt = (
        select(TestAssignment)
        .options(selectinload(TestAssignment.test))
        .where(TestAssignment.candidate_id == candidate_id)
    )
    return list(db.scalars(stmt))


def get_assignment_for_candidate(db: Session, candidate_id: int, assignment_id: int) -> TestAssignment | None:
    stmt = (
        select(TestAssignment)
        .options(selectinload(TestAssignment.test).selectinload(Test.questions).selectinload(Question.options))
        .where(TestAssignment.id == assignment_id, TestAssignment.candidate_id == candidate_id)
    )
    return db.scalar(stmt)


def submit_assignment(
    db: Session, assignment: TestAssignment, answers: list[AnswerSubmit]
) -> TestAssignment:
    questions_by_id = {q.id: q for q in assignment.test.questions}
    mcq_total = sum(1 for q in assignment.test.questions if q.type == "mcq_single")
    mcq_correct = 0

    for ans in answers:
        question = questions_by_id.get(ans.question_id)
        if not question:
            continue
        is_correct = None
        if question.type == "mcq_single" and ans.option_id is not None:
            correct_option = next((o for o in question.options if o.is_correct), None)
            is_correct = correct_option is not None and correct_option.id == ans.option_id
            if is_correct:
                mcq_correct += 1
        db.add(
            TestAnswer(
                assignment_id=assignment.id,
                question_id=ans.question_id,
                option_id=ans.option_id,
                text_answer=ans.text_answer,
                is_correct=is_correct,
            )
        )

    assignment.status = ASSIGNMENT_STATUS_SUBMITTED
    assignment.submitted_at = utcnow()
    assignment.mcq_total_count = mcq_total
    assignment.mcq_correct_count = mcq_correct
    db.commit()
    db.refresh(assignment)
    return assignment
