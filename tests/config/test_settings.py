import os
from project_qwe.config.settings import Settings


def test_database_url_from_settings() -> None:
    settings = Settings()
    assert settings.DATABASE_URL == "sqlite:///data/development.sqlite"


def test_database_url_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite:///data/test_custom.sqlite")
    custom_settings = Settings()
    assert custom_settings.DATABASE_URL == "sqlite:///data/test_custom.sqlite"


def test_cors_allowed_origins_defaults() -> None:
    settings = Settings()
    assert settings.CORS_ALLOWED_ORIGINS == [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]


def test_cors_allowed_origins_from_comma_separated_env(monkeypatch) -> None:
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://app.example.com/, http://localhost:5173 ",
    )
    custom_settings = Settings()
    assert custom_settings.CORS_ALLOWED_ORIGINS == [
        "https://app.example.com",
        "http://localhost:5173",
    ]


def test_cors_allowed_origins_from_json_env(monkeypatch) -> None:
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        '["https://web.example.com", "http://127.0.0.1:4173/"]',
    )
    custom_settings = Settings()
    assert custom_settings.CORS_ALLOWED_ORIGINS == [
        "https://web.example.com",
        "http://127.0.0.1:4173",
    ]
