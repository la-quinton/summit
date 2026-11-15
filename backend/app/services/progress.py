from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session as DbSession, select

from app.curriculum import TECHNIQUE_CATALOG, get_technique
from app.db_models import (
    LearningProfileModel,
    LessonCompletionModel,
    ProblemModel,
    SessionModel,
)
from app.models.requests import ProfileUpdateRequest
from app.models.responses import (
    Achievement,
    LearningProfileResponse,
    ProgressResponse,
    Recommendation,
    TechniqueMasteryPoint,
    WeeklyActivityPoint,
)


def _profile(db: DbSession, user_id: UUID) -> LearningProfileModel:
    profile = db.get(LearningProfileModel, user_id)
    if profile is None:
        profile = LearningProfileModel(user_id=user_id)
        db.add(profile)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            profile = db.get(LearningProfileModel, user_id)
            if profile is None:
                raise
        else:
            db.refresh(profile)
    return profile


def get_profile(db: DbSession, user_id: UUID) -> LearningProfileResponse:
    profile = _profile(db, user_id)
    return LearningProfileResponse(
        daily_goal_minutes=profile.daily_goal_minutes,
        preferred_session_seconds=profile.preferred_session_seconds,
        onboarding_completed=profile.onboarding_completed,
    )


def update_profile(
    db: DbSession, user_id: UUID, request: ProfileUpdateRequest
) -> LearningProfileResponse:
    profile = _profile(db, user_id)
    profile.daily_goal_minutes = request.daily_goal_minutes
    profile.preferred_session_seconds = request.preferred_session_seconds
    profile.onboarding_completed = request.onboarding_completed
    profile.updated_at = datetime.now(timezone.utc)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return LearningProfileResponse(
        daily_goal_minutes=profile.daily_goal_minutes,
        preferred_session_seconds=profile.preferred_session_seconds,
        onboarding_completed=profile.onboarding_completed,
    )


def complete_lesson(db: DbSession, user_id: UUID, technique_id: str) -> dict:
    if get_technique(technique_id) is None:
        raise ValueError("Technique not found")
    existing = db.exec(
        select(LessonCompletionModel)
        .where(LessonCompletionModel.user_id == user_id)
        .where(LessonCompletionModel.technique_id == technique_id)
    ).first()
    if existing is None:
        db.add(LessonCompletionModel(user_id=user_id, technique_id=technique_id))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    return {"technique_id": technique_id, "completed": True}


def get_progress(db: DbSession, user_id: UUID) -> ProgressResponse:
    profile = _profile(db, user_id)
    sessions = db.exec(
        select(SessionModel)
        .where(SessionModel.user_id == user_id)
        .order_by(SessionModel.start_time)
    ).all()
    session_ids = [session.id for session in sessions]
    problems = db.exec(
        select(ProblemModel)
        .where(ProblemModel.session_id.in_(session_ids))
        .where(ProblemModel.user_answer.is_not(None))
    ).all() if session_ids else []
    completions = db.exec(
        select(LessonCompletionModel).where(LessonCompletionModel.user_id == user_id)
    ).all()

    today = datetime.now(timezone.utc).date()
    activity: dict[date, dict[str, float]] = defaultdict(lambda: {"attempts": 0, "seconds": 0})
    technique_data: dict[str, dict[str, int]] = defaultdict(lambda: {"attempts": 0, "correct": 0})
    last_practised: dict[str, date] = {}
    by_session: dict[UUID, list[ProblemModel]] = defaultdict(list)
    for problem in problems:
        submitted = problem.submitted_at
        generated = problem.generated_at
        if submitted is None:
            continue
        day = submitted.astimezone(timezone.utc).date() if submitted.tzinfo else submitted.date()
        activity[day]["attempts"] += 1
        if generated is not None:
            start = generated.astimezone(timezone.utc) if generated.tzinfo else generated.replace(tzinfo=timezone.utc)
            end = submitted.astimezone(timezone.utc) if submitted.tzinfo else submitted.replace(tzinfo=timezone.utc)
            activity[day]["seconds"] += max(0, min((end - start).total_seconds(), 300))
        key = problem.technique_id or "unknown"
        technique_data[key]["attempts"] += 1
        technique_data[key]["correct"] += int(problem.user_answer == problem.answer)
        last_practised[key] = max(day, last_practised.get(key, day))
        by_session[problem.session_id].append(problem)

    active_days = sorted(day for day, values in activity.items() if values["attempts"] > 0)
    streak = 0
    cursor = today if today in active_days else today - timedelta(days=1)
    active_set = set(active_days)
    while cursor in active_set:
        streak += 1
        cursor -= timedelta(days=1)

    weekly_activity = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        values = activity.get(day, {"attempts": 0, "seconds": 0})
        weekly_activity.append(WeeklyActivityPoint(
            date=day.isoformat(),
            attempts=int(values["attempts"]),
            minutes=int((values["seconds"] + 59) // 60),
        ))

    titles = {item["id"]: item["title"] for item in TECHNIQUE_CATALOG}
    mastery = []
    for technique_id, values in technique_data.items():
        attempts = values["attempts"]
        accuracy = round(values["correct"] / attempts * 100, 1) if attempts else 0.0
        level = "developing" if attempts < 5 else "building" if accuracy < 75 else "confident"
        mastery.append(TechniqueMasteryPoint(
            technique_id=technique_id,
            title=titles.get(technique_id, technique_id.replace(".", " ").replace("_", " ").title()),
            attempts=attempts,
            accuracy=accuracy,
            level=level,
        ))
    mastery.sort(key=lambda item: (item.accuracy, -item.attempts))

    available = [item for item in TECHNIQUE_CATALOG if item.get("generator_id")]
    practiced = [item for item in available if item["id"] in technique_data]
    overdue = [item for item in practiced if (today - last_practised.get(item["id"], today)).days >= 3]
    weak = max(overdue, key=lambda item: (today - last_practised[item["id"]]).days) if overdue else min(
        practiced,
        key=lambda item: (
            technique_data[item["id"]]["correct"] / max(1, technique_data[item["id"]]["attempts"]),
            -technique_data[item["id"]]["attempts"],
        ),
    ) if practiced else None
    if weak is None:
        weak = available[0] if available else TECHNIQUE_CATALOG[0]
        reason = "Start with this technique to build your foundation."
    else:
        values = technique_data[weak["id"]]
        accuracy = round(values["correct"] / values["attempts"] * 100)
        days_since = (today - last_practised.get(weak["id"], today)).days
        if days_since >= 3:
            reason = f"You last practised this technique {days_since} days ago. A short review will help reinforce it."
        else:
            reason = (
                f"You've answered {values['attempts']} questions here with {accuracy}% accuracy. "
                "A short focused practice will help strengthen this skill."
            )
    recommendation = Recommendation(
        technique_id=weak["id"],
        title=weak["title"],
        reason=reason,
        generator_id=weak.get("generator_id"),
    )

    total_attempts = len(problems)
    correct = sum(problem.user_answer == problem.answer for problem in problems)
    accuracy = round(correct / total_attempts * 100, 1) if total_attempts else 0.0
    session_scores = [sum(item.user_answer == item.answer for item in attempts) for attempts in by_session.values()]
    session_accuracies = [
        (sum(item.user_answer == item.answer for item in attempts) / len(attempts)) * 100
        for attempts in by_session.values() if attempts
    ]
    today_seconds = activity.get(today, {"seconds": 0})["seconds"]
    today_minutes = int((today_seconds + 59) // 60) if today_seconds else 0
    total_lessons = len(TECHNIQUE_CATALOG)
    completed_lessons = len(completions)
    achievements = [
        Achievement(id="first-session", title="First steps", description="Complete your first practice session.", unlocked=bool(problems)),
        Achievement(id="ten-attempts", title="Getting started", description="Answer ten practice questions.", unlocked=total_attempts >= 10),
        Achievement(id="accuracy-80", title="Sharp thinking", description="Reach 80% accuracy over at least ten questions.", unlocked=total_attempts >= 10 and accuracy >= 80),
        Achievement(id="five-lessons", title="Curious mind", description="Complete five technique lessons.", unlocked=completed_lessons >= 5),
        Achievement(id="three-day-streak", title="Building a habit", description="Practise on three consecutive days.", unlocked=streak >= 3),
    ]

    return ProgressResponse(
        profile=LearningProfileResponse(
            daily_goal_minutes=profile.daily_goal_minutes,
            preferred_session_seconds=profile.preferred_session_seconds,
            onboarding_completed=profile.onboarding_completed,
        ),
        today_minutes=today_minutes,
        current_streak=streak,
        total_sessions=len(sessions),
        total_attempts=total_attempts,
        overall_accuracy=accuracy,
        personal_best_score=max(session_scores, default=0),
        personal_best_accuracy=round(max(session_accuracies, default=0.0), 1),
        completed_lessons=completed_lessons,
        completed_technique_ids=sorted(item.technique_id for item in completions),
        total_lessons=total_lessons,
        weekly_activity=weekly_activity,
        technique_mastery=mastery,
        recommendation=recommendation,
        achievements=achievements,
    )


def get_daily_challenge() -> dict:
    day = datetime.now(timezone.utc).date()
    candidates = [item for item in TECHNIQUE_CATALOG if item.get("generator_id")]
    if not candidates:
        raise ValueError("No challenge techniques are currently available")
    selected = candidates[day.toordinal() % len(candidates)]
    return {
        "date": day.isoformat(),
        "technique_id": selected["id"],
        "title": selected["title"],
        "description": selected["summary"],
        "generator_id": selected["generator_id"],
        "duration": 60,
    }
