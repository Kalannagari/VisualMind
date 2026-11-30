import pytest
from pydantic import ValidationError

from app.ai.scenes import SceneSpec

SCENE = dict(
    id="orbit",
    type="flow_diagram",
    title="Orbit",
    description="Gravity",
    explanation="Inward pull",
    sequence=1,
    elements=[{"id": "star", "label": "Star"}],
    actions=[{"type": "highlight", "target": "star"}],
)


@pytest.mark.parametrize(
    "change",
    [
        {},
        {"type": "chart"},
        {"elements": []},
        {"type": "script"},
        {"actions": [{"type": "move", "target": "unknown"}]},
        {"actions": [{"type": "connect", "target": "star"}]},
        {"actions": [{"type": "update_text", "target": "star"}]},
        {"actions": [{"type": "move", "target": "star", "dx": 90}]},
    ],
)
def test_scene_contract(change):
    if not change:
        assert SceneSpec.model_validate(SCENE).actions[0].target == "star"
    else:
        with pytest.raises(ValidationError):
            SceneSpec.model_validate({**SCENE, **change})
