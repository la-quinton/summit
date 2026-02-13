from pydantic import BaseModel
from typing import Optional

class Problem(BaseModel):
    question: str
    answer: int
    user_answer: int | None = None