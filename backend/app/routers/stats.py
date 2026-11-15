from fastapi import APIRouter, Depends
from sqlmodel import Session as DbSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db_models import UserModel
from app.models.responses import StatsResponse
from app.services.stats import get_stats

stats_router = APIRouter(prefix="/api/v1/stats", tags=["stats"])


@stats_router.get("", response_model=StatsResponse)
def read_stats(
    db: DbSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
) -> StatsResponse:
    return get_stats(db, current_user.id)
