from uuid import UUID

from sqlmodel import Session as DbSession

from app.models.requests import SessionCreateRequest
from app.models.responses import Problem, SessionResponse
from app.services.sessions import create_session, get_next_problem


def create_session_controller(
    db: DbSession, request: SessionCreateRequest, user_id: UUID | None
) -> SessionResponse:
    return create_session(db, request.duration, request.techniques, user_id)


def get_next_problem_controller(
    db: DbSession, session_id: UUID, user_id: UUID | None
) -> Problem:
    return get_next_problem(db, session_id, user_id)
