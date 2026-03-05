from sqlmodel import Session as DbSession
from sqlmodel import select

from app.auth import create_access_token, hash_password, verify_password
from app.db_models import UserModel
from app.models.requests.auth import LoginRequest, RegisterRequest
from app.models.responses.auth import TokenResponse


def register_user(db: DbSession, request: RegisterRequest) -> TokenResponse:
    existing = db.exec(select(UserModel).where(UserModel.email == request.email)).first()
    if existing:
        raise ValueError("An account with this email already exists")

    user = UserModel(
        email=request.email,
        hashed_password=hash_password(request.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)


def login_user(db: DbSession, request: LoginRequest) -> TokenResponse:
    user = db.exec(select(UserModel).where(UserModel.email == request.email)).first()

    if not user or not verify_password(request.password, user.hashed_password):
        raise ValueError("Invalid email or password")

    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)
