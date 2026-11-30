import logging

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError

from app.config import Settings
from app.main import create_app

TEST_URL = "postgresql+psycopg://tester:private@localhost:1/sample"


@pytest.fixture
def app():
    return create_app(Settings(database_url=TEST_URL, _env_file=None))


@pytest.mark.parametrize(
    "url", ["sqlite:///test", "postgresql://localhost/db", "invalid"]
)
def test_invalid_configuration(url):
    with pytest.raises(ValidationError):
        Settings(database_url=url, _env_file=None)


def test_configuration_hides_password():
    assert "private" not in repr(Settings(database_url=TEST_URL, _env_file=None))


def test_database_url_is_required(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_liveness_is_independent_of_database(app):
    with TestClient(app) as client:
        for path in ("/health", "/api/v1/health"):
            assert client.get(path).json() == {"status": "ok"}


def test_database_unavailable(app, monkeypatch):
    def unavailable():
        raise OperationalError("private", {}, Exception("secret"))

    with TestClient(app) as client:
        monkeypatch.setattr(app.state.engine, "connect", unavailable)
        response = client.get("/api/v1/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable"}


def test_unexpected_error_is_sanitized(app, caplog):
    @app.get("/broken")
    def broken():
        raise RuntimeError("private-detail")

    with TestClient(app, raise_server_exceptions=False) as client:
        with caplog.at_level(logging.ERROR):
            response = client.get("/broken")
        assert response.status_code == 500
        assert response.json() == {"detail": "Internal server error"}
        assert "private-detail" not in caplog.text
