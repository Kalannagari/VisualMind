from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError
from test_generation import EXPLANATION, INTENT
from test_lessons import studio
from test_scenes import SCENE

from app.ai.contracts import Intent
from app.ai.scenes import ScenePlan
from app.generation import generate_one
from app.questions import QuizItem, Reply


def test_scoped_questions_and_history(studio):
    app, c = studio
    provider = MagicMock()
    key = c.post(
        "/api/v1/lessons", json={"topic": "Orbit", "request_key": str(uuid4())}
    ).json()["id"]
    path = "/api/v1/lessons/" + key

    def generate(prompt, ctx, schema):
        if schema is Intent:
            return schema.model_validate(INTENT)
        if schema is ScenePlan:
            return schema.model_validate({"scenes": [SCENE]})
        return schema.model_validate(EXPLANATION)

    provider.generate.side_effect = generate
    while c.get(path).json()["status"] == "PENDING":
        generate_one(app.state.sessions, provider)
    assert "COMPLETED" in c.get(path + "/events").text
    app.state.provider = MagicMock()
    app.state.provider.generate.return_value = Reply(
        answer="Inward acceleration.", quiz=[]
    )
    q = {"question": "Why?", "scene_id": "orbit"}
    assert (
        c.post(path + "/questions", json={**q, "scene_id": "missing"}).status_code
        == 422
    )
    assert c.post(path + "/questions", json=q).status_code == 200
    assert app.state.provider.generate.call_args.args[1]["scene"]["id"] == "orbit"
    assert len(c.get(path + "/questions").json()) == 1
    assert c.post(path + "/questions", json={**q, "mode": "quiz"}).status_code == 503


def test_invalid_quiz():
    with pytest.raises(ValidationError):
        QuizItem(
            kind="multiple_choice",
            question="Pick",
            choices=["A", "B"],
            answer="C",
            explanation="Reason",
        )
