from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import Field, model_validator
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.access import database, identity
from app.ai.contracts import Contract, Paragraph, Short
from app.ai.prompts import FOLLOW_UP
from app.ai.provider import GenerationError
from app.lessons import owned
from app.models import Chapter, Conversation, Message, Scene, User

router = APIRouter(prefix="/api/v1/lessons", tags=["Questions"])


class QuizItem(Contract):
    kind: Literal["multiple_choice", "short_answer"]
    question: Short
    choices: list[Short] = Field(max_length=4)
    answer: Short
    explanation: Paragraph

    @model_validator(mode="after")
    def check_choices(self):
        if self.kind == "multiple_choice" and (
            len(set(self.choices)) < 2 or self.answer not in self.choices
        ):
            raise ValueError("Invalid quiz options")
        if self.kind == "short_answer" and self.choices:
            raise ValueError("Short answers cannot contain choices")
        return self


class Reply(Contract):
    answer: Paragraph
    quiz: list[QuizItem] = Field(max_length=5)


class Question(Contract):
    question: str = Field(min_length=1, max_length=1200)
    scene_id: Short | None = None
    chapter_id: str | None = Field(default=None, max_length=36)
    mode: Literal["question", "simpler", "detail", "example", "quiz"] = "question"


def messages(db, lesson_id, limit):
    return db.scalars(
        select(Message)
        .join(Conversation)
        .where(Conversation.lesson_id == lesson_id)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(limit)
    ).all()[::-1]


@router.get("/{lesson_id}/questions")
def history(
    lesson_id: UUID, db: Session = Depends(database), user: User = Depends(identity)
):
    owned(db, user.id, lesson_id)
    return [{"question": m.question, **m.reply} for m in messages(db, lesson_id, 20)]


@router.post("/{lesson_id}/questions")
def ask(
    lesson_id: UUID,
    data: Question,
    request: Request,
    db: Session = Depends(database),
    user: User = Depends(identity),
):
    row = owned(db, user.id, lesson_id)
    if row.status != "COMPLETED":
        raise HTTPException(409, "Finish generating the lesson first.")
    context = {
        "original_input": row.topic[:4000],
        "level": row.level,
        "lesson": row.summary,
        "question": data.question,
        "mode": data.mode,
        "history": [
            [m.question, m.reply["answer"][:800]] for m in messages(db, lesson_id, 4)
        ],
    }
    if data.chapter_id:
        try:
            chapter = db.get(Chapter, UUID(data.chapter_id))
        except ValueError:
            chapter = None
        if not chapter or chapter.lesson_id != lesson_id:
            raise HTTPException(422, "Unknown chapter.")
        context["chapter"] = chapter.content
    if data.scene_id:
        scene = db.scalar(
            select(Scene)
            .join(Chapter)
            .where(
                Chapter.lesson_id == lesson_id, Scene.spec["id"].astext == data.scene_id
            )
        )
        if scene is None:
            raise HTTPException(422, "Unknown scene.")
        context["scene"] = scene.spec
    db.commit()
    try:
        reply = request.app.state.provider.generate(FOLLOW_UP, context, Reply)
    except GenerationError:
        raise HTTPException(
            503, "The learning assistant is temporarily unavailable."
        ) from None
    if data.mode == "quiz" and not reply.quiz:
        raise HTTPException(503, "Quiz generation was unsuccessful.")
    db.execute(
        insert(Conversation)
        .values(lesson_id=lesson_id, user_id=user.id)
        .on_conflict_do_nothing(index_elements=["lesson_id"])
    )
    conversation_id = db.scalar(
        select(Conversation.id).where(Conversation.lesson_id == lesson_id)
    )
    db.add(
        Message(
            conversation_id=conversation_id,
            question=data.question,
            reply=reply.model_dump(),
        )
    )
    db.commit()
    return reply
