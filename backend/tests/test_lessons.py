import os
from uuid import uuid4

import pytest
from fastapi import Response
from fastapi.testclient import TestClient

from app.access import COOKIE, issue_session
from app.config import Settings
from app.lessons import transition
from app.main import create_app
from app.models import Lesson, User


@pytest.fixture
def studio():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated test PostgreSQL")
    app = create_app(Settings(database_url=url, requests_per_minute=10000))
    with TestClient(app, headers={"X-VisualMind-Request": "1"}) as client:
        with app.state.sessions.begin() as db:
            user = User()
            db.add(user)
            db.flush()
            response = Response()
            issue_session(db, user, response, False)
            cookie = response.headers["set-cookie"].split(";")[0].split("=", 1)[1]
        client.cookies.set(COOKIE, cookie)
        yield app, client


def test_create_list_detail_delete_and_ownership(studio):
    app, client = studio
    data = {"topic": "Orbital motion", "request_key": str(uuid4())}
    path = "/api/v1/lessons"
    assert client.post(path, json={**data, "topic": " "}).status_code == 422
    result = client.post(path, json=data)
    assert result.status_code == 202
    key = result.json()["id"]
    assert client.post(path, json=data).json()["id"] == key
    assert client.post(path, json={**data, "topic": "Other"}).status_code == 409
    assert client.get(path, params={"limit": 1}).json()["items"][0]["id"] == key
    assert client.get(path, params={"offset": 1}).json()["items"] == []
    assert client.get(f"{path}/{uuid4()}").status_code == 404
    assert client.get(f"{path}/{key}").json()["title"]
    client.cookies.clear()
    assert client.get(f"{path}/{key}").status_code == 401


def test_delete(studio):
    _, client = studio
    key = client.post(
        "/api/v1/lessons", json={"topic": "Test", "request_key": str(uuid4())}
    ).json()["id"]
    assert client.delete(f"/api/v1/lessons/{key}").status_code == 204
    assert client.get(f"/api/v1/lessons/{key}").status_code == 404


def test_state_machine():
    lesson = Lesson(status="PENDING")
    with pytest.raises(ValueError):
        transition(lesson, "COMPLETED", "Done")
    transition(lesson, "PROCESSING", "Preparing")
    transition(lesson, "COMPLETED", "Done")
    with pytest.raises(ValueError):
        transition(lesson, "PROCESSING", "Again")
