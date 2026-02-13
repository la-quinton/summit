from pydantic import BaseModel

class AnswerSubmitResponse(BaseModel):
    correct: bool          
    current_score: int
