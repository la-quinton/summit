from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session as DbSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db_models import UserModel
from app.services.progress import complete_lesson

from app.curriculum import CURRICULUM, get_technique

curriculum_router = APIRouter(prefix="/api/v1/curriculum", tags=["curriculum"])


@curriculum_router.get("")
def read_curriculum() -> dict:
    """Return the topic/technique/lesson catalogue used by SUMMIT."""
    return CURRICULUM


@curriculum_router.get("/techniques/{technique_id:path}")
def read_technique(technique_id: str) -> dict:
    technique = get_technique(technique_id)
    if technique is None:
        raise HTTPException(status_code=404, detail="Technique not found")
    return technique


@curriculum_router.post("/techniques/{technique_id}/complete")
def mark_lesson_complete(
    technique_id: str,
    db: DbSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> dict:
    try:
        return complete_lesson(db, current_user.id, technique_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
