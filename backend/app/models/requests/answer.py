from uuid import UUID

from pydantic import BaseModel


class AnswerSubmitRequest(BaseModel):
    session_id: UUID
    answer: int
