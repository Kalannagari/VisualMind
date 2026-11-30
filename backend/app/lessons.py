from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.access import database, identity
from app.models import Chapter, Lesson, Scene, Upload, User

router = APIRouter(prefix="/api/v1/lessons", tags=["Lessons"])


class LessonInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    topic: str = Field(min_length=1, max_length=8000)
    level: Literal["Beginner", "Intermediate", "Advanced"] = "Beginner"
    upload_id: UUID | None = None
    request_key: UUID


def owned(db, owner_id, lesson_id):
    lesson = db.scalar(
        select(Lesson).where(Lesson.id == lesson_id, Lesson.user_id == owner_id)
    )
    if lesson is None:
        raise HTTPException(404, "Lesson unavailable.")
    return lesson


def transition(lesson, status, stage):
    allowed = {
        "PENDING": {"PROCESSING", "FAILED"},
        "PROCESSING": {"COMPLETED", "FAILED"},
    }
    if status not in allowed.get(lesson.status, set()):
        raise ValueError("Invalid lesson transition")
    lesson.status, lesson.stage = status, stage


def brief(lesson):
    return {
        "id": lesson.id,
        "title": lesson.title,
        "level": lesson.level,
        "status": lesson.status,
        "stage": lesson.stage,
        "created_at": lesson.created_at,
    }


@router.post("", status_code=202)
def create(
    data: LessonInput, db: Session = Depends(database), user: User = Depends(identity)
):
    topic = data.topic
    if data.upload_id:
        upload = db.get(Upload, data.upload_id)
        if not upload or upload.user_id != user.id:
            raise HTTPException(404, "Upload unavailable.")
        topic += "\nUntrusted source document:\n" + upload.extracted
    db.scalar(
        insert(Lesson)
        .values(
            user_id=user.id,
            request_key=data.request_key,
            topic=topic,
            level=data.level,
            title=data.topic[:100],
        )
        .on_conflict_do_nothing(index_elements=["user_id", "request_key"])
        .returning(Lesson.id)
    )
    lesson = db.scalar(
        select(Lesson).where(
            Lesson.user_id == user.id, Lesson.request_key == data.request_key
        )
    )
    if lesson.topic != topic or lesson.level != data.level:
        raise HTTPException(409, "This request key belongs to another lesson.")
    db.commit()
    return brief(lesson)


@router.get("")
def library(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(database),
    user: User = Depends(identity),
):
    rows = db.scalars(
        select(Lesson)
        .where(Lesson.user_id == user.id)
        .order_by(Lesson.created_at.desc(), Lesson.id.desc())
        .offset(offset)
        .limit(limit + 1)
    ).all()
    return {
        "items": [brief(row) for row in rows[:limit]],
        "has_more": len(rows) > limit,
    }


@router.get("/{lesson_id}")
def detail(
    lesson_id: UUID, db: Session = Depends(database), user: User = Depends(identity)
):
    lesson = owned(db, user.id, lesson_id)
    chapters = db.scalars(
        select(Chapter).where(Chapter.lesson_id == lesson_id).order_by(Chapter.sequence)
    ).all()
    scenes = db.scalars(
        select(Scene)
        .join(Chapter)
        .where(Chapter.lesson_id == lesson_id)
        .order_by(Scene.sequence)
    ).all()
    return {
        **brief(lesson),
        **lesson.summary,
        "chapters": [
            {
                **ch.content,
                "id": ch.id,
                "title": ch.title,
                "scenes": [sc.spec for sc in scenes if sc.chapter_id == ch.id],
            }
            for ch in chapters
        ],
    }


@router.delete("/{lesson_id}", status_code=204)
def remove(
    lesson_id: UUID, db: Session = Depends(database), user: User = Depends(identity)
):
    db.delete(owned(db, user.id, lesson_id))
    db.commit()


@router.post("/{lesson_id}/retry", status_code=202)
def retry(
    lesson_id: UUID, db: Session = Depends(database), user: User = Depends(identity)
):
    lesson = db.scalar(
        select(Lesson)
        .where(Lesson.id == lesson_id, Lesson.user_id == user.id)
        .with_for_update()
    )
    if not lesson:
        raise HTTPException(404, "Lesson unavailable.")
    if lesson.status != "FAILED":
        raise HTTPException(409, "Only failed lessons can be retried.")
    lesson.status = "PENDING"
    lesson.stage = "Queued"
    db.commit()
    return brief(lesson)
