from pydantic import BaseModel, Field


class AnswerSubmitResponse(BaseModel):
    correct: bool
    current_score: int
    correct_answer: int
    explanation: str | None = None
    solution_steps: list[str] = Field(default_factory=list)
