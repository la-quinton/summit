from pydantic import BaseModel
from uuid import UUID

class AnswerSubmitRequest(BaseModel):
    session_id: UUID           
    answer: int        
