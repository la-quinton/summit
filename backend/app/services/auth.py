from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session as DbSession
from sqlmodel import select

from app.core.security import create_access_token, hash_password, verify_password
from app.db_models import LearningProfileModel, LessonCompletionModel, ProblemModel, SessionModel, UserModel
from app.models.requests import LoginRequest, RegisterRequest
from app.models.responses import TokenResponse


def register_user(db: DbSession, request: RegisterRequest) -> TokenResponse:
    email = request.email.strip().casefold()
    existing = db.exec(select(UserModel).where(func.lower(UserModel.email) == email)).first()
    if existing:
        raise ValueError("An account with this email already exists")

    user = UserModel(email=email, hashed_password=hash_password(request.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise ValueError("An account with this email already exists") from error
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(str(user.id)))


def login_user(db: DbSession, request: LoginRequest) -> TokenResponse:
    email = request.email.strip().casefold()
    user = db.exec(select(UserModel).where(func.lower(UserModel.email) == email)).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise ValueError("Invalid email or password")
    return TokenResponse(access_token=create_access_token(str(user.id)))


def delete_user_account(db: DbSession, user: UserModel) -> None:
    """Delete account-owned learning data in dependency order."""
    sessions = db.exec(select(SessionModel).where(SessionModel.user_id == user.id)).all()
    for session in sessions:
        problems = db.exec(select(ProblemModel).where(ProblemModel.session_id == session.id)).all()
        for problem in problems:
            db.delete(problem)
        db.delete(session)
    profile = db.get(LearningProfileModel, user.id)
    if profile is not None:
        db.delete(profile)
    completions = db.exec(select(LessonCompletionModel).where(LessonCompletionModel.user_id == user.id)).all()
    for completion in completions:
        db.delete(completion)
    db.delete(user)
    db.commit()
