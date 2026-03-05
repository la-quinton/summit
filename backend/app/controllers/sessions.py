from typing import Optional
from uuid import UUID

from fastapi import HTTPException
from sqlmodel import Session as DbSession

from app.models.requests.session import SessionCreateRequest
from app.models.responses.problem import Problem
from app.models.responses.session import SessionResponse
from app.services.sessions import create_session, get_next_problem


def create_session_controller(
    db: DbSession,
    request: SessionCreateRequest,
    user_id: Optional[UUID],
) -> SessionResponse:
    return create_session(db, request.duration, request.techniques, user_id)


def get_next_problem_controller(db: DbSession, session_id: UUID) -> Problem:
    try:
        return get_next_problem(db, session_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))