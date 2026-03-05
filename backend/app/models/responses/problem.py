from pydantic import BaseModel


class Problem(BaseModel):
    question: str
    answer: int
    user_answer: int | None = None
