"""Export the renderer's input schema from the validated backend contract."""

import json
from pathlib import Path
from app.ai.scenes import SceneSpec

target = (
    Path(__file__).resolve().parents[1]
    / "frontend/src/features/player/scene.schema.json"
)
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(
    json.dumps(SceneSpec.model_json_schema(), indent=2) + "\n", encoding="utf-8"
)
