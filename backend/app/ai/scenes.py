from typing import Annotated, Literal

from pydantic import Field, model_validator

from app.ai.contracts import Contract, Paragraph, Short

ID = Annotated[str, Field(pattern=r"^[a-zA-Z][a-zA-Z0-9_-]{0,39}$")]
SceneKind = Literal[
    "flow_diagram",
    "sequence_diagram",
    "process_flow",
    "concept_map",
    "comparison",
    "code_walkthrough",
    "mathematical_steps",
    "chart",
]


class Element(Contract):
    id: ID
    label: Short
    detail: str = Field(default="", max_length=300)
    value: float | None = Field(default=None, ge=-1000000, le=1000000)


class Action(Contract):
    type: Literal[
        "appear",
        "disappear",
        "move",
        "highlight",
        "connect",
        "transform",
        "update_text",
        "pulse",
    ]
    target: ID
    to: ID | None = None
    text: Short | None = None
    dx: int = Field(default=0, ge=-30, le=30)
    dy: int = Field(default=0, ge=-30, le=30)


class SceneSpec(Contract):
    id: ID
    type: SceneKind
    title: Short
    description: Paragraph
    explanation: Paragraph
    sequence: int = Field(ge=1, le=6)
    elements: list[Element] = Field(min_length=1, max_length=8)
    actions: list[Action] = Field(min_length=1, max_length=16)

    @model_validator(mode="after")
    def references(self):
        ids = {e.id for e in self.elements}
        if len(ids) != len(self.elements):
            raise ValueError("Duplicate element")
        if self.type == "chart" and any(e.value is None for e in self.elements):
            raise ValueError("A chart requires numeric values")
        for a in self.actions:
            if a.target not in ids or (a.to is not None and a.to not in ids):
                raise ValueError("Unknown element")
            if a.type == "connect" and (not a.to or a.to == a.target):
                raise ValueError("A connection requires another element")
            if a.type == "update_text" and not a.text:
                raise ValueError("Missing replacement text")
        return self


class ScenePlan(Contract):
    scenes: list[SceneSpec] = Field(min_length=1, max_length=6)

    @model_validator(mode="after")
    def sequence_and_identity(self):
        if len({s.id for s in self.scenes}) != len(self.scenes) or [
            s.sequence for s in self.scenes
        ] != list(range(1, len(self.scenes) + 1)):
            raise ValueError("Invalid scene ordering or identity")
        return self


def concept_outline(chapter):
    """Make a compact visual from the concepts already verified for this chapter."""
    elements = [Element(id="chapter", label=chapter.title)]
    actions = [Action(type="highlight", target="chapter")]
    for i, concept in enumerate(chapter.concepts, 1):
        target = f"concept-{i}"
        elements.append(Element(id=target, label=concept))
        actions.extend(
            [
                Action(type="connect", target="chapter", to=target),
                Action(type="highlight", target=target),
            ]
        )
    return SceneSpec(
        id=f"scene-{chapter.sequence}",
        sequence=chapter.sequence,
        type="concept_map",
        title=chapter.title,
        description=chapter.takeaway,
        explanation=chapter.steps[0],
        elements=elements,
        actions=actions,
    )
