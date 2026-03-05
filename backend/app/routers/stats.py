from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session as DbSession

from app.auth import get_current_user
from app.database import get_db
from app.db_models import UserModel
from app.models.responses.stats import StatsResponse
from app.services.stats import get_stats

stats_router = APIRouter(prefix="/api/v1/stats", tags=["stats"])


@stats_router.get("", response_model=StatsResponse)
def read_stats(
    db: DbSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> StatsResponse:
    try:
        return get_stats(db, current_user.id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))