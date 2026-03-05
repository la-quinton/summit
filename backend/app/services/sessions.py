import random
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlmodel import Session as DbSession
from sqlmodel import select

from app.db_models import ProblemModel, SessionModel
from app.domain.session import Session
from app.models.responses import AnswerSubmitResponse, Problem, SessionResponse
from app.techniques import techniques_registry


def create_session(
    db: DbSession, duration: int, techniques: list[str], user_id: Optional[UUID]
) -> SessionResponse:
    for technique in techniques:
        if technique not in techniques_registry:
            raise ValueError(f"Unknown technique: {technique}")

    first_technique_class = techniques_registry[techniques[0]]
    domain_session = Session(duration_seconds=duration, technique_obj=first_technique_class())

    db_session = SessionModel(
        id=domain_session.id,
        techniques=techniques,
        duration=duration,
        start_time=domain_session.start_time,
        end_time=domain_session.end_time,
        score=0,
        user_id=user_id,
    )
    
    db.add(db_session)
    db.commit()
    db.refresh(db_session)

    return SessionResponse(
        id=db_session.id,
        start_time=db_session.start_time,
        end_time=db_session.end_time,
        duration=db_session.duration,
        techniques=db_session.techniques,
        problems=[],
        score=db_session.score,
    )


def get_next_problem(db: DbSession, session_id: UUID) -> Problem:
    db_session = db.get(SessionModel, session_id)
    if not db_session:
        raise ValueError("Session not found")

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if now > db_session.end_time:
        raise ValueError("Session has expired")

    technique_name = random.choice(db_session.techniques)
    technique_class = techniques_registry.get(technique_name)
    if not technique_class:
        raise ValueError(f"Unknown technique: {technique_name}")

    generated = technique_class().generate_problem()

    problem = ProblemModel(
        session_id=session_id,
        question=generated["question"],
        answer=generated["answer"],
    )
    db.add(problem)
    db.commit()
    db.refresh(problem)

    return Problem(
        question=problem.question,
        answer=problem.answer,
        user_answer=None,
    )


def get_session_by_id(db: DbSession, session_id: UUID) -> SessionResponse:
    db_session = db.get(SessionModel, session_id)
    if not db_session:
        raise ValueError(f"Session with id {session_id} not found")

    problems = [
        Problem(
            question=p.question,
            answer=p.answer,
            user_answer=p.user_answer,
        )
        for p in db_session.problems
    ]

    return SessionResponse(
        id=db_session.id,
        start_time=db_session.start_time,
        end_time=db_session.end_time,
        duration=db_session.duration,
        techniques=db_session.techniques,
        problems=problems,
        score=db_session.score,
    )


def submit_answer(db: DbSession, session_id: UUID, answer: int) -> AnswerSubmitResponse:
    db_session = db.get(SessionModel, session_id)
    if not db_session:
        raise ValueError("Session not found")

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if now > db_session.end_time:
        raise ValueError("Session has expired")

    statement = (
        select(ProblemModel)
        .where(ProblemModel.session_id == session_id)
        .where(ProblemModel.user_answer == None) # noqa:E711
        .order_by(ProblemModel.id)  # type: ignore[arg-type]
    )
    problem = db.exec(statement).first()

    if not problem:
        raise ValueError("No unanswered problem found")

    is_correct = answer == problem.answer
    problem.user_answer = answer
    problem.submitted_at = now

    if is_correct:
        db_session.score += 1

    db.add(problem)
    db.add(db_session)
    db.commit()

    return AnswerSubmitResponse(correct=is_correct, current_score=db_session.score)
