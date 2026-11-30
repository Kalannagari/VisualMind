from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Short = Annotated[str, Field(min_length=1, max_length=200)]
Paragraph = Annotated[str, Field(min_length=1, max_length=2400)]
Points = Annotated[list[Short], Field(min_length=1, max_length=6)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)


class Intent(Contract):
    topic: Short
    category: Short
    objective: Paragraph
    complexity: Literal["Beginner", "Intermediate", "Advanced"]
    prerequisites: list[Short] = Field(max_length=6)
    approach: Short


class ChapterText(Contract):
    sequence: int = Field(ge=1, le=6)
    title: Short
    concepts: Points
    steps: list[Paragraph] = Field(min_length=1, max_length=6)
    example: Paragraph
    takeaway: Short


class Explanation(Contract):
    title: Short
    overview: Paragraph
    objectives: Points
    chapters: list[ChapterText] = Field(min_length=1, max_length=6)
    takeaways: Points

    @model_validator(mode="after")
    def ordered(self):
        if [c.sequence for c in self.chapters] != list(
            range(1, len(self.chapters) + 1)
        ):
            raise ValueError("Chapter sequences must start at one and be consecutive")
        return self
