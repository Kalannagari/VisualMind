import json
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from pydantic import ValidationError
from test_lessons import studio

from app.ai.contracts import Explanation, Intent
from app.ai.provider import ChatProvider, GenerationError
from app.config import Settings
from app.generation import generate_one

EXPLANATION = {
    "title": "Orbits",
    "overview": "Gravity bends the path.",
    "objectives": ["Explain an orbit"],
    "chapters": [
        {
            "sequence": 1,
            "title": "Gravity",
            "concepts": ["Force"],
            "steps": ["Gravity pulls inward."],
            "example": "The Moon orbits Earth.",
            "takeaway": "Gravity bends motion.",
        }
    ],
    "takeaways": ["Velocity matters."],
}
INTENT = {
    "topic": "Orbits",
    "category": "Physics",
    "objective": "Explain orbits",
    "complexity": "Beginner",
    "prerequisites": [],
    "approach": "Trace the path",
}


@pytest.mark.parametrize(
    "bad",
    [
        {},
        {**EXPLANATION, "chapters": []},
        {**EXPLANATION, "chapters": [{**EXPLANATION["chapters"][0], "sequence": 2}]},
    ],
)
def test_reject_invalid_explanation(bad):
    with pytest.raises(ValidationError):
        Explanation.model_validate(bad)


def test_provider_limits_retries():
    provider = ChatProvider(
        Settings(
            database_url="postgresql+psycopg://localhost/test", openai_api_key="test"
        )
    )
    with patch("app.ai.provider.urlopen", side_effect=TimeoutError) as call:
        with pytest.raises(GenerationError):
            provider.generate("test", {}, Intent)
        assert call.call_count == 2


@pytest.mark.parametrize("fails", [False, True])
def test_generation_is_atomic(studio, fails):
    app, client = studio
    key = client.post(
        "/api/v1/lessons", json={"topic": "Orbits", "request_key": str(uuid4())}
    ).json()["id"]
    provider = MagicMock()
    provider.generate.side_effect = lambda prompt, context, schema: (
        schema.model_validate(INTENT if schema is Intent else EXPLANATION)
        if not fails
        else schema.model_validate({})
    )
    for _ in range(100):
        generate_one(app.state.sessions, provider)
        lesson = client.get("/api/v1/lessons/" + key).json()
        if lesson["status"] in ("COMPLETED", "FAILED"):
            break
    assert lesson["status"] == ("FAILED" if fails else "COMPLETED")
    assert len(lesson["chapters"]) == (0 if fails else 1)
