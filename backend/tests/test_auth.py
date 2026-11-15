import pytest

from app.models.requests import LoginRequest, RegisterRequest
from app.services.auth import login_user, register_user


class TestRegisterUser:
    def test_register_returns_token(self, db):
        result = register_user(db, RegisterRequest(email="a@example.com", password="password123"))
        assert result.access_token
        assert len(result.access_token) > 20

    def test_duplicate_email_raises_case_insensitively(self, db):
        register_user(db, RegisterRequest(email="b@example.com", password="password123"))
        with pytest.raises(ValueError, match="already exists"):
            register_user(db, RegisterRequest(email="B@example.com", password="otherpass123"))

    def test_token_type_is_bearer(self, db):
        result = register_user(db, RegisterRequest(email="c@example.com", password="password123"))
        assert result.token_type == "bearer"


class TestLoginUser:
    def test_login_returns_token(self, db):
        register_user(db, RegisterRequest(email="d@example.com", password="mypassword123"))
        result = login_user(db, LoginRequest(email="D@Example.com", password="mypassword123"))
        assert result.access_token

    def test_wrong_password_raises(self, db):
        register_user(db, RegisterRequest(email="e@example.com", password="correctpass"))
        with pytest.raises(ValueError, match="Invalid"):
            login_user(db, LoginRequest(email="e@example.com", password="wrongpass"))

    def test_unknown_email_raises(self, db):
        with pytest.raises(ValueError, match="Invalid"):
            login_user(db, LoginRequest(email="nobody@example.com", password="password123"))
