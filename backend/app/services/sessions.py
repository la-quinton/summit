import random
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session as DbSession, select

from app.curriculum import get_technique
from app.db_models import ProblemModel, SessionModel
from app.models.responses import AnswerSubmitResponse, Problem, SessionResponse
from app.techniques import techniques_registry
from app.techniques.mental_strategies import MENTAL_STRATEGY_REGISTRY


def _utc(value: datetime) -> datetime:
    """SQLite may return naive datetimes; persisted values are interpreted as UTC."""
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _owned_session(db: DbSession, session_id: UUID, user_id: UUID | None) -> SessionModel:
    session = db.get(SessionModel, session_id)
    # Guest sessions belong to the guest flow; authenticated sessions belong to
    # exactly one account. A UUID alone is not permission to cross that boundary.
    if session is None or session.user_id != user_id:
        raise ValueError("Session not found")
    return session


def _generator_for(name: str):
    if name in MENTAL_STRATEGY_REGISTRY:
        return MENTAL_STRATEGY_REGISTRY[name]
    return techniques_registry.get(name)


def _legacy_technique_id(name: str) -> str:
    return "legacy." + name.lower().replace(" ", "-").replace("×", "x")


def _choose_session_technique(db: DbSession, session: SessionModel) -> str:
    """In mixed practice, gently favour the least accurate technique so far."""
    if len(session.techniques) == 1:
        return session.techniques[0]
    answered = db.exec(
        select(ProblemModel)
        .where(ProblemModel.session_id == session.id)
        .where(ProblemModel.user_answer.is_not(None))
    ).all()
    totals: dict[str, list[int]] = {}
    for problem in answered:
        key = problem.technique_id
        if key is None:
            continue
        counts = totals.setdefault(key, [0, 0])
        counts[0] += 1
        counts[1] += int(problem.user_answer == problem.answer)
    session_ids = {
        name: getattr(_generator_for(name), "technique_id", None) or _legacy_technique_id(name)
        for name in session.techniques
    }
    practiced = [name for name, technique_id in session_ids.items() if technique_id in totals]
    if practiced and random.random() < 0.7:
        return min(
            practiced,
            key=lambda name: (
                totals[session_ids[name]][1] / max(1, totals[session_ids[name]][0]),
                -totals[session_ids[name]][0],
            ),
        )
    return random.choice(session.techniques)


def create_session(
    db: DbSession, duration: int, techniques: list[str], user_id: UUID | None
) -> SessionResponse:
    if not 10 <= duration <= 300:
        raise ValueError("Session duration must be between 10 and 300 seconds")
    if not techniques or len(techniques) > 25:
        raise ValueError("Select between 1 and 25 techniques")
    if len(techniques) != len(set(techniques)):
        raise ValueError("Techniques must not contain duplicates")
    for technique in techniques:
        if _generator_for(technique) is None:
            raise ValueError(f"Unknown technique: {technique}")

    started = datetime.now(timezone.utc)
    db_session = SessionModel(
        techniques=techniques,
        duration=duration,
        start_time=started,
        end_time=started + timedelta(seconds=duration),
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


def get_next_problem(db: DbSession, session_id: UUID, user_id: UUID | None = None) -> Problem:
    db_session = _owned_session(db, session_id, user_id)
    if datetime.now(timezone.utc) > _utc(db_session.end_time):
        raise ValueError("Session has expired")

    # Make fetching the next problem idempotent: a retry or double-click must
    # not create several unanswered questions for the same session.
    pending = db.exec(
        select(ProblemModel)
        .where(ProblemModel.session_id == session_id)
        .where(ProblemModel.user_answer.is_(None))
        .order_by(ProblemModel.generated_at)
    ).first()
    if pending is not None:
        return Problem(
            id=pending.id,
            question=pending.question,
            answer=None,
            user_answer=None,
            technique_id=pending.technique_id,
            difficulty=pending.difficulty,
            skill_tags=pending.skill_tags,
            generated_at=pending.generated_at,
        )

    technique_name = _choose_session_technique(db, db_session)
    technique_class = _generator_for(technique_name)
    if technique_class is None:
        raise ValueError(f"Unknown technique: {technique_name}")
    existing_questions = set(db.exec(
        select(ProblemModel.question).where(ProblemModel.session_id == session_id)
    ).all())
    generated = None
    for _ in range(50):
        candidate = technique_class().generate_problem()
        if candidate["question"] not in existing_questions:
            generated = candidate
            break
    if generated is None:
        raise ValueError("Could not generate a fresh question for this session")

    technique_id = generated.get("technique_id") or _legacy_technique_id(technique_name)
    curriculum_technique = get_technique(technique_id)
    difficulty = curriculum_technique["difficulty"] if curriculum_technique else "foundation"
    skill_tags = curriculum_technique["tags"] if curriculum_technique else [technique_id]
    problem = ProblemModel(
        session_id=session_id,
        question=generated["question"],
        answer=int(generated["answer"]),
        technique_id=technique_id,
        difficulty=difficulty,
        skill_tags=skill_tags,
        explanation=generated.get("explanation"),
        solution_steps=generated.get("solution_steps", []),
    )
    db.add(problem)
    try:
        db.commit()
    except IntegrityError:
        # A concurrent request may have inserted the single pending question.
        # The partial unique index is the final guard; return that winner.
        db.rollback()
        pending = db.exec(
            select(ProblemModel)
            .where(ProblemModel.session_id == session_id)
            .where(ProblemModel.user_answer.is_(None))
            .order_by(ProblemModel.generated_at)
        ).first()
        if pending is None:
            raise
        problem = pending
    else:
        db.refresh(problem)
    return Problem(
        id=problem.id,
        question=problem.question,
        answer=None,
        user_answer=None,
        technique_id=problem.technique_id,
        difficulty=problem.difficulty,
        skill_tags=problem.skill_tags,
        generated_at=problem.generated_at,
    )


def get_session_by_id(
    db: DbSession, session_id: UUID, user_id: UUID | None = None
) -> SessionResponse:
    db_session = _owned_session(db, session_id, user_id)
    problems = [
        Problem(
            id=p.id,
            question=p.question,
            # Reveal the answer only after the user has submitted an attempt.
            answer=p.answer if p.user_answer is not None else None,
            user_answer=p.user_answer,
            technique_id=p.technique_id,
            difficulty=p.difficulty,
            skill_tags=p.skill_tags,
            explanation=p.explanation if p.user_answer is not None else None,
            solution_steps=p.solution_steps if p.user_answer is not None else [],
            generated_at=p.generated_at,
        )
        for p in sorted(db_session.problems, key=lambda item: _utc(item.generated_at))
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


def submit_answer(
    db: DbSession, session_id: UUID, answer: int, user_id: UUID | None = None
) -> AnswerSubmitResponse:
    db_session = _owned_session(db, session_id, user_id)
    now = datetime.now(timezone.utc)
    if now > _utc(db_session.end_time):
        raise ValueError("Session has expired")

    problem = db.exec(
        select(ProblemModel)
        .where(ProblemModel.session_id == session_id)
        .where(ProblemModel.user_answer.is_(None))
        .order_by(ProblemModel.generated_at)
    ).first()
    if problem is None:
        raise ValueError("No unanswered problem found")

    is_correct = answer == problem.answer
    # Conditional updates make the attempt single-submit even when duplicate
    # requests arrive concurrently. Score increments happen in the same transaction.
    attempt_update = db.exec(
        update(ProblemModel)
        .where(ProblemModel.id == problem.id)
        .where(ProblemModel.user_answer.is_(None))
        .values(user_answer=answer, submitted_at=now)
    )
    if attempt_update.rowcount != 1:
        db.rollback()
        raise ValueError("No unanswered problem found")
    if is_correct:
        db.exec(
            update(SessionModel)
            .where(SessionModel.id == session_id)
            .values(score=SessionModel.score + 1)
        )
    db.commit()
    db.refresh(problem)
    db.refresh(db_session)
    return AnswerSubmitResponse(
        correct=is_correct,
        current_score=db_session.score,
        correct_answer=problem.answer,
        explanation=problem.explanation,
        solution_steps=problem.solution_steps,
    )
