from collections import defaultdict
from uuid import UUID

from sqlmodel import Session as DbSession, select

from app.curriculum import TECHNIQUE_CATALOG
from app.db_models import ProblemModel, SessionModel
from app.models.responses import SessionHistoryPoint, StatsResponse, TechniqueBreakdown

_CURRICULUM_NAMES = {item["id"]: item["title"] for item in TECHNIQUE_CATALOG}


def _legacy_technique_id(name: str) -> str:
    return "legacy." + name.lower().replace(" ", "-").replace("×", "x")


def _display_name(technique_id: str) -> str:
    if technique_id in _CURRICULUM_NAMES:
        return _CURRICULUM_NAMES[technique_id]
    return technique_id.removeprefix("legacy.").replace("-", " ").title()


def get_stats(db: DbSession, user_id: UUID) -> StatsResponse:
    sessions = db.exec(
        select(SessionModel)
        .where(SessionModel.user_id == user_id)
        .order_by(SessionModel.start_time)
    ).all()
    if not sessions:
        return StatsResponse(total_sessions=0, total_problems=0, overall_accuracy=0.0, history=[], technique_breakdown=[])

    session_ids = [session.id for session in sessions]
    answered = db.exec(
        select(ProblemModel)
        .where(ProblemModel.session_id.in_(session_ids))
        .where(ProblemModel.user_answer.is_not(None))
    ).all()

    total = len(answered)
    correct_total = sum(problem.user_answer == problem.answer for problem in answered)
    accuracy = round(correct_total / total * 100, 2) if total else 0.0

    by_session: dict[UUID, list[ProblemModel]] = defaultdict(list)
    for problem in answered:
        by_session[problem.session_id].append(problem)

    history = []
    for index, session in enumerate(sessions, start=1):
        attempts = by_session.get(session.id, [])
        correct = sum(problem.user_answer == problem.answer for problem in attempts)
        history.append(SessionHistoryPoint(
            session_number=index,
            score=correct,
            total=len(attempts),
            accuracy=round(correct / len(attempts) * 100, 1) if attempts else 0.0,
        ))

    sessions_by_id = {session.id: session for session in sessions}
    technique_counts: dict[str, dict[str, float]] = defaultdict(lambda: {"correct": 0, "total": 0, "time": 0, "time_count": 0})
    for problem in answered:
        key = problem.technique_id
        if key is None:
            historical_techniques = sessions_by_id[problem.session_id].techniques
            key = _legacy_technique_id(historical_techniques[0]) if len(historical_techniques) == 1 else "legacy.mixed"
        counts = technique_counts[key]
        counts["total"] += 1
        counts["correct"] += int(problem.user_answer == problem.answer)
        if problem.submitted_at is not None and problem.generated_at is not None:
            elapsed = (problem.submitted_at - problem.generated_at).total_seconds()
            if 0 < elapsed < 300:
                counts["time"] += elapsed
                counts["time_count"] += 1

    breakdown = []
    for key, counts in technique_counts.items():
        attempts = int(counts["total"])
        correct = int(counts["correct"])
        breakdown.append(TechniqueBreakdown(
            technique=_display_name(key),
            correct=correct,
            total=attempts,
            accuracy=round(correct / attempts * 100, 1),
            avg_seconds=round(counts["time"] / counts["time_count"], 1) if counts["time_count"] else None,
        ))
    breakdown.sort(key=lambda item: (item.accuracy, -(item.avg_seconds or 0)))

    return StatsResponse(
        total_sessions=len(sessions),
        total_problems=total,
        overall_accuracy=accuracy,
        history=history[-20:],
        technique_breakdown=breakdown,
    )
