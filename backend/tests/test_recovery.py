from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from test_lessons import studio

from app.generation import claim
from app.models import Lesson


def test_stale_job_can_be_retried_only_by_owner(studio):
    app, c = studio
    path = "/api/v1/lessons"
    key = c.post(path, json={"topic": "Gravity", "request_key": str(uuid4())}).json()[
        "id"
    ]
    with app.state.sessions.begin() as db:
        row = db.get(Lesson, UUID(key))
        row.status = "PROCESSING"
        row.updated_at = datetime.now(timezone.utc) - timedelta(hours=1)
    claim(app.state.sessions)
    assert c.get(path + "/" + key).json()["status"] == "FAILED"
    assert c.post(path + "/" + key + "/retry").status_code == 202
    assert c.post(path + "/" + key + "/retry").status_code == 409


def test_sanitize_validation_and_body_limits(studio):
    _, c = studio
    response = c.post(
        "/api/v1/auth/login", json={"email": "invalid", "password": "sensitive-string"}
    )
    assert response.status_code == 422 and "sensitive-string" not in response.text
    assert c.post("/api/v1/lessons", content=b"x" * 70000).status_code == 413
