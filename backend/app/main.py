from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import get_settings
from app.core.database import engine
from app.core.logging_config import configure_logging
from app.routers.auth import auth_router
from app.routers.curriculum import curriculum_router
from app.routers.progress import progress_router
from app.routers.sessions import sessions_router
from app.routers.stats import stats_router
from app.routers.techniques import techniques_router

configure_logging()
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(curriculum_router)
app.include_router(sessions_router)
app.include_router(progress_router)
app.include_router(stats_router)
app.include_router(techniques_router)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness endpoint: confirms the API process is responding."""
    return {"status": "OK"}


@app.get("/health/ready")
def readiness() -> dict[str, str]:
    """Readiness endpoint: confirms the API can reach its database."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as error:
        from fastapi import HTTPException

        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    return {"status": "READY"}
