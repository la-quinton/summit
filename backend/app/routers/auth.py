from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session as DbSession

from app.database import get_db
from app.models.requests.auth import LoginRequest, RegisterRequest
from app.models.responses.auth import TokenResponse
from app.services.auth import login_user, register_user

auth_router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@auth_router.post("/register", response_model=TokenResponse)
def register(request: RegisterRequest, db: DbSession = Depends(get_db)) -> TokenResponse:
    try:
        return register_user(db, request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@auth_router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: DbSession = Depends(get_db)) -> TokenResponse:
    try:
        return login_user(db, request)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))