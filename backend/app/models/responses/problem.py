from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class Problem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID | None = None
    question: str
    # The answer is deliberately absent until the attempt has been submitted.
    answer: int | None = None
    user_answer: int | None = None
    technique_id: str | None = None
    difficulty: str | None = None
    skill_tags: list[str] = Field(default_factory=list)
    explanation: str | None = None
    solution_steps: list[str] = Field(default_factory=list)
    generated_at: datetime | None = None
