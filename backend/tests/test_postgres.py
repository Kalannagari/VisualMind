import os

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_real_postgres():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to exercise live PostgreSQL")
    with TestClient(create_app(Settings(database_url=url))) as client:
        response = client.get("/api/v1/ready")
        assert response.status_code == 200
        assert response.json() == {"status": "ready"}
