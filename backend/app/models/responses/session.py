from datetime import datetime
from pydantic import BaseModel
from typing import List
from uuid import UUID

from .problem import Problem

class SessionResponse(BaseModel):
    id: UUID
    start_time: datetime
    end_time: datetime
    duration: int
    techniques: list[str]
    problems: List[Problem]
    score: int
