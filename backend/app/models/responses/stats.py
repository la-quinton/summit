from typing import Optional

from pydantic import BaseModel


class SessionHistoryPoint(BaseModel):
    session_number: int
    score: int
    total: int
    accuracy: float


class TechniqueBreakdown(BaseModel):
    technique: str
    correct: int
    total: int
    accuracy: float
    avg_seconds: Optional[float] = None


class StatsResponse(BaseModel):
    total_sessions: int
    total_problems: int
    overall_accuracy: float
    history: list[SessionHistoryPoint]
    technique_breakdown: list[TechniqueBreakdown]
