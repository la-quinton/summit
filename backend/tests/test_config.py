import pytest

from app.core.config import Settings


def test_valid_production_configuration_is_accepted():
    settings = Settings(
        environment="production",
        secret_key="a-unique-production-secret-that-is-long-enough",
        database_url="postgresql://summit:strong-password@db.example/summit",
        cors_origins="https://summit.app",
    )
    settings.validate_production_security()


@pytest.mark.parametrize(
    "overrides",
    [
        {"secret_key": "local-development-only-change-me"},
        {"secret_key": "too-short"},
        {"secret_key": "REPLACE_WITH_A_LONG_RANDOM_SECRET_VALUE_123456789"},
        {"database_url": "postgresql://summit:REPLACE_WITH_PASSWORD@db/summit"},
        {"cors_origins": "https://your-domain.example"},
        {"database_url": "sqlite:///./summit.db"},
        {"database_url": "postgresql://maths:maths@db/summit"},
        {"cors_origins": "*"},
        {"cors_origins": "http://localhost:5173"},
    ],
)
def test_unsafe_production_configuration_is_rejected(overrides):
    values = {
        "environment": "production",
        "secret_key": "a-unique-production-secret-that-is-long-enough",
        "database_url": "postgresql://summit:strong-password@db.example/summit",
        "cors_origins": "https://summit.app",
    }
    values.update(overrides)
    with pytest.raises(ValueError):
        Settings(**values).validate_production_security()


def test_cors_origins_are_normalised():
    settings = Settings(cors_origins=" https://one.example/ , https://two.example ")
    assert settings.cors_origin_list == ["https://one.example", "https://two.example"]
