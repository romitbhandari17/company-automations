from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.test import Question, QuestionOption, Test
from app.schemas.test import QuestionCreate, TestCreate, TestUpdate


def create_test(db: Session, tenant_id: int, data: TestCreate) -> Test:
    test = Test(tenant_id=tenant_id, title=data.title, description=data.description)
    db.add(test)
    db.commit()
    db.refresh(test)
    return test


def get_tests(db: Session, tenant_id: int) -> list[Test]:
    stmt = select(Test).where(Test.tenant_id == tenant_id)
    return list(db.scalars(stmt))


def get_test(db: Session, tenant_id: int, test_id: int) -> Test | None:
    stmt = (
        select(Test)
        .options(selectinload(Test.questions).selectinload(Question.options))
        .where(Test.tenant_id == tenant_id, Test.id == test_id)
    )
    return db.scalar(stmt)


def update_test(db: Session, test: Test, data: TestUpdate) -> Test:
    if data.title is not None:
        test.title = data.title
    if data.description is not None:
        test.description = data.description
    if data.status is not None:
        test.status = data.status
    db.commit()
    db.refresh(test)
    return test


def add_question(db: Session, test: Test, data: QuestionCreate) -> Question:
    order_index = len(test.questions)
    question = Question(test_id=test.id, prompt=data.prompt, type=data.type, order_index=order_index)
    db.add(question)
    db.flush()
    for i, opt in enumerate(data.options):
        db.add(
            QuestionOption(
                question_id=question.id, text=opt.text, is_correct=opt.is_correct, order_index=i
            )
        )
    db.commit()
    db.refresh(question)
    return question


def get_question(db: Session, test_id: int, question_id: int) -> Question | None:
    stmt = (
        select(Question)
        .options(selectinload(Question.options))
        .where(Question.test_id == test_id, Question.id == question_id)
    )
    return db.scalar(stmt)


def delete_question(db: Session, question: Question) -> None:
    db.delete(question)
    db.commit()
