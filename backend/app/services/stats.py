from uuid import UUID

from sqlmodel import Session as DbSession
from sqlmodel import select

from app.db_models import ProblemModel, SessionModel
from app.models.responses import SessionHistoryPoint, StatsResponse, TechniqueBreakdown


def get_stats(db: DbSession, user_id: UUID) -> StatsResponse:
    sessions = db.exec(
        select(SessionModel)
        .where(SessionModel.user_id == user_id)
        .order_by(SessionModel.start_time)  # type: ignore[arg-type]
    ).all()

    if not sessions:
        return StatsResponse(
            total_sessions=0,
            total_problems=0,
            overall_accuracy=0.0,
            history=[],
            technique_breakdown=[],
        )

    session_ids = [s.id for s in sessions]

    problems = db.exec(
        select(ProblemModel)
        .where(ProblemModel.session_id.in_(session_ids))  # type: ignore[attr-defined]
        .where(ProblemModel.user_answer != None)  # noqa: E711
    ).all()

    total_problems = len(problems)
    total_correct = sum(1 for p in problems if p.user_answer == p.answer)
    overall_accuracy = round((total_correct / total_problems * 100), 2) if total_problems else 0.0

    problems_by_session: dict[UUID, list[ProblemModel]] = {}
    for p in problems:
        problems_by_session.setdefault(p.session_id, []).append(p)

    history: list[SessionHistoryPoint] = []
    for i, session in enumerate(sessions, start=1):
        session_problems = problems_by_session.get(session.id, [])
        answered = len(session_problems)
        correct = sum(1 for p in session_problems if p.user_answer == p.answer)
        accuracy = round((correct / answered * 100), 1) if answered else 0.0
        history.append(
            SessionHistoryPoint(
                session_number=i,
                score=correct,
                total=answered,
                accuracy=accuracy,
            )
        )

    history = history[-20:]

    technique_totals: dict[str, dict] = {}

    for session in sessions:
        session_problems = problems_by_session.get(session.id, [])
        if not session_problems:
            continue

        timed_problems = [p for p in session_problems if p.submitted_at is not None]
        timed_problems.sort(key=lambda p: p.submitted_at)  # type: ignore[arg-type, return-value]

        response_times = []
        for idx, problem in enumerate(timed_problems):
            if idx == 0:
                delta = (problem.submitted_at - session.start_time).total_seconds()  # type: ignore[operator]
            else:
                delta = (
                    problem.submitted_at - timed_problems[idx - 1].submitted_at
                ).total_seconds()  # type: ignore[operator]
            if 0 < delta < 300:
                response_times.append(delta)

        avg_time = sum(response_times) / len(response_times) if response_times else None

        num_techniques = len(session.techniques)
        if num_techniques == 0:
            continue

        answered = len(session_problems)
        correct = sum(1 for p in session_problems if p.user_answer == p.answer)

        for technique in session.techniques:
            if technique not in technique_totals:
                technique_totals[technique] = {
                    "correct": 0,
                    "total": 0,
                    "time_sum": 0.0,
                    "time_count": 0,
                }
            technique_totals[technique]["total"] += answered / num_techniques
            technique_totals[technique]["correct"] += correct / num_techniques
            if avg_time is not None:
                technique_totals[technique]["time_sum"] += avg_time
                technique_totals[technique]["time_count"] += 1

    breakdown: list[TechniqueBreakdown] = []
    for technique, counts in technique_totals.items():
        total = round(counts["total"])
        correct = round(counts["correct"])
        if total == 0:
            continue
        accuracy = round((correct / total * 100), 1)
        avg_seconds = (
            round(counts["time_sum"] / counts["time_count"], 1)
            if counts["time_count"] > 0
            else None
        )
        breakdown.append(
            TechniqueBreakdown(
                technique=technique,
                correct=correct,
                total=total,
                accuracy=accuracy,
                avg_seconds=avg_seconds,
            )
        )

    breakdown.sort(key=lambda x: (-(x.avg_seconds or 0), x.accuracy))

    return StatsResponse(
        total_sessions=len(sessions),
        total_problems=total_problems,
        overall_accuracy=overall_accuracy,
        history=history,
        technique_breakdown=breakdown,
    )
