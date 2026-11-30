from io import BytesIO
from uuid import uuid4

import boto3
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from moto import mock_aws
from PIL import Image
from pypdf import PdfWriter
from test_lessons import studio

from app.uploads import Extracted, extract


def credentials():
    return {
        "email": f"person-{uuid4().hex}@example.org",
        "password": "just-a-test-password",
    }


def test_accounts_and_isolation(studio):
    app, a = studio
    login = credentials()
    a.cookies.clear()
    assert a.post("/api/v1/auth/register", json=login).status_code == 201
    assert a.get("/api/v1/auth/me").json()["email"] == login["email"]
    assert "HttpOnly" in a.post("/api/v1/auth/login", json=login).headers["set-cookie"]
    lesson = a.post(
        "/api/v1/lessons", json={"topic": "Test", "request_key": str(uuid4())}
    ).json()["id"]
    with TestClient(app, headers={"X-VisualMind-Request": "1"}) as b:
        assert b.post("/api/v1/auth/register", json=credentials()).status_code == 201
        for suffix in ("", "/questions", "/events"):
            assert b.get("/api/v1/lessons/" + lesson + suffix).status_code == 404
        assert b.delete("/api/v1/lessons/" + lesson).status_code == 404
    cookie = a.cookies.get("visualmind_session")
    assert a.post("/api/v1/auth/logout").status_code == 204
    a.cookies.set("visualmind_session", cookie)
    assert a.get("/api/v1/auth/me").status_code == 401
    assert (
        a.post(
            "/api/v1/auth/login", json={**login, "password": "incorrect-password"}
        ).status_code
        == 401
    )


def test_csrf_and_rate_limit(studio):
    app, client = studio
    response = client.post(
        "/api/v1/auth/logout", headers={"sec-fetch-site": "cross-site"}
    )
    assert response.status_code == 403
    app.state.settings.requests_per_minute = 1
    client.post("/api/v1/auth/login", json=credentials())
    assert client.post("/api/v1/auth/login", json=credentials()).status_code == 429


@mock_aws
def test_file_ownership(studio):
    app, a = studio
    app.state.settings.s3_bucket = "visualmind-tests"
    boto3.client("s3", region_name="us-east-1").create_bucket(Bucket="visualmind-tests")
    upload = a.post(
        "/api/v1/uploads",
        files={"file": ("notes.txt", b"Velocity changes in an orbit.", "text/plain")},
    )
    assert upload.status_code == 201
    data = {
        "topic": "Explain",
        "request_key": str(uuid4()),
        "upload_id": upload.json()["id"],
    }
    assert a.post("/api/v1/lessons", json=data).status_code == 202
    assert (
        a.post(
            "/api/v1/uploads",
            files={"file": ("bad.pdf", b"not a pdf", "application/pdf")},
        ).status_code
        == 415
    )
    assert (
        a.post(
            "/api/v1/uploads", files={"file": ("empty.txt", b"", "text/plain")}
        ).status_code
        == 413
    )
    assert a.post("/api/v1/auth/register", json=credentials()).status_code == 201
    assert a.post("/api/v1/lessons", json=data).status_code == 404


def test_png_is_decoded_before_vision():
    data = BytesIO()
    Image.new("RGB", (2, 2), "red").save(data, format="PNG")

    class Vision:
        def describe_image(self, image, schema):
            assert image.startswith("/9j/")
            return Extracted(text="Red square")

    assert extract(data.getvalue(), "a.png", "image/png", Vision()) == "Red square"
    with pytest.raises(HTTPException):
        extract(data.getvalue(), "a.jpg", "image/jpeg", Vision())


def test_blank_pdf_has_no_text():
    pdf = PdfWriter()
    pdf.add_blank_page(width=200, height=200)
    data = BytesIO()
    pdf.write(data)
    with pytest.raises(HTTPException, match="No readable text"):
        extract(data.getvalue(), "blank.pdf", "application/pdf", None)
