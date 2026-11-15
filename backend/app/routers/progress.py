from fastapi import APIRouter, Depends
from sqlmodel import Session as DbSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db_models import UserModel
from app.models.requests import ProfileUpdateRequest
from app.models.responses import LearningProfileResponse, ProgressResponse
from app.services.progress import get_daily_challenge, get_profile, get_progress, update_profile

progress_router = APIRouter(prefix="/api/v1", tags=["learning progress"])


@progress_router.get("/progress", response_model=ProgressResponse)
def read_progress(
    db: DbSession = Depends(get_db), current_user: UserModel = Depends(get_current_user)
) -> ProgressResponse:
    return get_progress(db, current_user.id)


@progress_router.get("/profile", response_model=LearningProfileResponse)
def read_profile(
    db: DbSession = Depends(get_db), current_user: UserModel = Depends(get_current_user)
) -> LearningProfileResponse:
    return get_profile(db, current_user.id)


@progress_router.put("/profile", response_model=LearningProfileResponse)
def save_profile(
    request: ProfileUpdateRequest,
    db: DbSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> LearningProfileResponse:
    return update_profile(db, current_user.id, request)


@progress_router.get("/daily-challenge")
def daily_challenge() -> dict:
    return get_daily_challenge()
