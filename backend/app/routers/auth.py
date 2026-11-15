from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlmodel import Session as DbSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db_models import UserModel
from app.models.requests import LoginRequest, RegisterRequest
from app.models.responses import TokenResponse
from app.services.auth import delete_user_account, login_user, register_user

auth_router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@auth_router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(request: RegisterRequest, db: DbSession = Depends(get_db)) -> TokenResponse:
    try:
        return register_user(db, request)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@auth_router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: DbSession = Depends(get_db)) -> TokenResponse:
    try:
        return login_user(db, request)
    except ValueError as error:
        raise HTTPException(status_code=401, detail=str(error)) from error


@auth_router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_account(
    db: DbSession = Depends(get_db), current_user: UserModel = Depends(get_current_user)
) -> Response:
    delete_user_account(db, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
