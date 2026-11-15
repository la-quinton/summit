from pydantic import BaseModel


class LearningProfileResponse(BaseModel):
    daily_goal_minutes: int
    preferred_session_seconds: int
    onboarding_completed: bool


class WeeklyActivityPoint(BaseModel):
    date: str
    attempts: int
    minutes: int


class TechniqueMasteryPoint(BaseModel):
    technique_id: str
    title: str
    attempts: int
    accuracy: float
    level: str


class Recommendation(BaseModel):
    technique_id: str
    title: str
    reason: str
    generator_id: str | None = None


class Achievement(BaseModel):
    id: str
    title: str
    description: str
    unlocked: bool


class ProgressResponse(BaseModel):
    profile: LearningProfileResponse
    today_minutes: int
    current_streak: int
    total_sessions: int
    total_attempts: int
    overall_accuracy: float
    personal_best_score: int
    personal_best_accuracy: float
    completed_lessons: int
    completed_technique_ids: list[str]
    total_lessons: int
    weekly_activity: list[WeeklyActivityPoint]
    technique_mastery: list[TechniqueMasteryPoint]
    recommendation: Recommendation
    achievements: list[Achievement]
