from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session as DbSession

from app.controllers.sessions import create_session_controller, get_next_problem_controller
from app.core.database import get_db
from app.core.security import get_optional_user
from app.db_models import UserModel
from app.models.requests import AnswerSubmitRequest, SessionCreateRequest
from app.models.responses import AnswerSubmitResponse, Problem, SessionResponse
from app.services.sessions import get_session_by_id, submit_answer

sessions_router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])


def _not_found(error: ValueError) -> HTTPException:
    return HTTPException(status_code=404, detail=str(error))


@sessions_router.post("", response_model=SessionResponse)
def create_session_endpoint(
    request: SessionCreateRequest,
    db: DbSession = Depends(get_db),
    current_user: UserModel | None = Depends(get_optional_user),
) -> SessionResponse:
    try:
        return create_session_controller(db, request, current_user.id if current_user else None)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@sessions_router.post("/answer", response_model=AnswerSubmitResponse)
def submit_answer_endpoint(
    request: AnswerSubmitRequest,
    db: DbSession = Depends(get_db),
    current_user: UserModel | None = Depends(get_optional_user),
) -> AnswerSubmitResponse:
    try:
        return submit_answer(db, request.session_id, request.answer, current_user.id if current_user else None)
    except ValueError as error:
        status_code = 400 if "expired" in str(error).lower() or "unanswered" in str(error).lower() else 404
        raise HTTPException(status_code=status_code, detail=str(error)) from error


@sessions_router.get("/{session_id}/next_problem", response_model=Problem)
def get_next_problem(
    session_id: UUID,
    db: DbSession = Depends(get_db),
    current_user: UserModel | None = Depends(get_optional_user),
) -> Problem:
    try:
        return get_next_problem_controller(db, session_id, current_user.id if current_user else None)
    except ValueError as error:
        status_code = 400 if "expired" in str(error).lower() else 404
        raise HTTPException(status_code=status_code, detail=str(error)) from error


@sessions_router.get("/{session_id}", response_model=SessionResponse)
def read_session(
    session_id: UUID,
    db: DbSession = Depends(get_db),
    current_user: UserModel | None = Depends(get_optional_user),
) -> SessionResponse:
    try:
        return get_session_by_id(db, session_id, current_user.id if current_user else None)
    except ValueError as error:
        raise _not_found(error) from error
