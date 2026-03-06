from fastapi import APIRouter

from app.techniques import techniques_registry

techniques_router = APIRouter(prefix="/api/v1/techniques", tags=["techniques"])


@techniques_router.get("")
def list_techniques() -> dict:
    return {"techniques": list(techniques_registry.keys())}
