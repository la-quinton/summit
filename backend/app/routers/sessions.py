from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session as DbSession

from app.auth import get_current_user, get_optional_user
from app.controllers.sessions import create_session_controller, get_next_problem_controller
from app.database import get_db
from app.db_models import UserModel
from app.models.requests.answer import AnswerSubmitRequest
from app.models.requests.session import SessionCreateRequest
from app.models.responses.answer import AnswerSubmitResponse
from app.models.responses.problem import Problem
from app.models.responses.session import SessionResponse
from app.services.sessions import get_session_by_id, submit_answer

sessions_router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])


@sessions_router.post("", response_model=SessionResponse)
def create_session_endpoint(
    request: SessionCreateRequest,
    db: DbSession = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_optional_user),
) -> SessionResponse:
    return create_session_controller(db, request, current_user.id if current_user else None)


@sessions_router.post("/answer", response_model=AnswerSubmitResponse)
def submit_answer_endpoint(
    request: AnswerSubmitRequest,
    db: DbSession = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_optional_user),
) -> AnswerSubmitResponse:
    try:
        return submit_answer(db, request.session_id, request.answer)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@sessions_router.get("/{session_id}/next_problem")
def get_next_problem(
    session_id: UUID,
    db: DbSession = Depends(get_db),
    current_user: Optional[UserModel] = Depends(get_optional_user),
) -> Problem:
    return get_next_problem_controller(db, session_id)


@sessions_router.get("/{session_id}", response_model=SessionResponse)
def read_session(
    session_id: UUID,
    db: DbSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> SessionResponse:
    try:
        return get_session_by_id(db, session_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))