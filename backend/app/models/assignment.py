from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin

ASSIGNMENT_STATUS_ASSIGNED = "assigned"
ASSIGNMENT_STATUS_SUBMITTED = "submitted"


class TestAssignment(Base, TimestampMixin):
    """Links a candidate to a test an admin assigned them. One assignment = one attempt."""

    __tablename__ = "test_assignments"
    __table_args__ = (UniqueConstraint("test_id", "candidate_id", name="uq_assignment_test_candidate"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    test_id: Mapped[int] = mapped_column(ForeignKey("tests.id"), nullable=False, index=True)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidates.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default=ASSIGNMENT_STATUS_ASSIGNED, nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # Auto-graded score across mcq_single questions only, e.g. "3/5". Text answers are not auto-scored.
    mcq_correct_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    mcq_total_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    test: Mapped["Test"] = relationship()
    candidate: Mapped["Candidate"] = relationship()
    answers: Mapped[list["TestAnswer"]] = relationship(back_populates="assignment", cascade="all, delete-orphan")


class TestAnswer(Base, TimestampMixin):
    """A candidate's answer to a single question within an assignment/attempt."""

    __tablename__ = "test_answers"
    __table_args__ = (UniqueConstraint("assignment_id", "question_id", name="uq_answer_assignment_question"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    assignment_id: Mapped[int] = mapped_column(ForeignKey("test_assignments.id"), nullable=False, index=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False, index=True)
    option_id: Mapped[int | None] = mapped_column(ForeignKey("question_options.id"), nullable=True)
    text_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_correct: Mapped[bool | None] = mapped_column(nullable=True)  # only set for mcq_single questions

    assignment: Mapped["TestAssignment"] = relationship(back_populates="answers")
