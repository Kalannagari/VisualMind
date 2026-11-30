import logging
from datetime import datetime, timedelta, timezone
from threading import Event
from time import monotonic

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.ai.contracts import Explanation, Intent
from app.ai.prompts import EXPLAIN, INTENT, PLAN
from app.ai.provider import GenerationError, ProviderUnavailable
from app.ai.scenes import ScenePlan, concept_outline
from app.lessons import transition
from app.models import Chapter, Lesson, Scene

log = logging.getLogger("visualmind.worker")


def claim(sessions):
    with sessions.begin() as db:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=8)
        stale = db.scalars(
            select(Lesson)
            .where(Lesson.status == "PROCESSING", Lesson.updated_at < cutoff)
            .with_for_update(skip_locked=True)
            .limit(10)
        )
        for row in stale:
            transition(row, "FAILED", "Generation interrupted. Please try again.")
        row = db.scalar(
            select(Lesson)
            .where(Lesson.status == "PENDING")
            .order_by(Lesson.created_at)
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if row is None:
            return None
        transition(row, "PROCESSING", "Understanding your question")
        return row.id, {"input": row.topic, "level": row.level}


def stage(sessions, key, name, overview=None):
    with sessions.begin() as db:
        row = db.get(Lesson, key)
        if row is None or row.status != "PROCESSING":
            raise ValueError("Lesson no longer active")
        row.stage = name
        if overview is not None:
            row.summary = {"overview": overview}


def generate_one(sessions, provider, scene_planning="model"):
    job = claim(sessions)
    if job is None:
        return False
    key, context = job
    start = monotonic()
    try:
        intent = provider.generate(INTENT, context, Intent)
        if intent.complexity != context["level"]:
            raise ValueError("Incorrect level")
        stage(sessions, key, "Preparing the explanation")
        lesson = provider.generate(
            EXPLAIN, {**context, "intent": intent.model_dump()}, Explanation
        )
        stage(sessions, key, "Designing visual scenes", lesson.overview)
        if scene_planning == "outline":
            visuals = [concept_outline(chapter) for chapter in lesson.chapters]
        else:
            visuals = []
            try:
                plan = provider.generate(PLAN, lesson.model_dump(), ScenePlan)
                stage(sessions, key, "Validating animations")
                if len(plan.scenes) == len(lesson.chapters):
                    visuals = plan.scenes
            except (GenerationError, ValidationError):
                log.warning(
                    "Visual planning unavailable, preserving chapter explanations"
                )
        stage(sessions, key, "Finalizing your lesson")
        with sessions.begin() as db:
            row = db.get(Lesson, key, with_for_update=True)
            if row is None or row.status != "PROCESSING":
                return True
            row.title = lesson.title
            row.summary = {
                **lesson.model_dump(exclude={"chapters"}),
                "intent": intent.model_dump(),
            }
            for chapter in lesson.chapters:
                saved = Chapter(
                    lesson_id=key,
                    sequence=chapter.sequence,
                    title=chapter.title,
                    content=chapter.model_dump(exclude={"title"}),
                )
                db.add(saved)
                if visuals:
                    db.flush()
                    spec = visuals[chapter.sequence - 1]
                    db.add(
                        Scene(chapter_id=saved.id, sequence=1, spec=spec.model_dump())
                    )
            transition(row, "COMPLETED", "Ready")
        log.info("Generation completed duration_ms=%d", (monotonic() - start) * 1000)
    except Exception as exc:
        log.warning("Generation failed type=%s", type(exc).__name__)
        with sessions.begin() as db:
            row = db.get(Lesson, key, with_for_update=True)
            if row and row.status == "PROCESSING":
                transition(
                    row,
                    "FAILED",
                    str(exc)
                    if isinstance(exc, ProviderUnavailable)
                    else "Generation failed. Check the AI provider and try again.",
                )
    return True


def run_worker(sessions, provider, stop: Event, scene_planning="model"):
    while not stop.is_set():
        try:
            if generate_one(sessions, provider, scene_planning):
                continue
        except SQLAlchemyError:
            log.warning("Worker database unavailable")
        stop.wait(1.5)
