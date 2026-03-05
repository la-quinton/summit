from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from .problem import Problem


class SessionResponse(BaseModel):
    id: UUID
    start_time: datetime
    end_time: datetime
    duration: int
    techniques: list[str]
    problems: list[Problem]
    score: int
