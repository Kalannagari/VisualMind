from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Record(Base):
    __abstract__ = True
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class User(Record):
    __tablename__ = "users"
    email: Mapped[str | None] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str | None]
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class SessionToken(Record):
    __tablename__ = "sessions"
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    digest: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Lesson(Record):
    __tablename__ = "lessons"
    __table_args__ = (
        CheckConstraint("status IN ('PENDING','PROCESSING','COMPLETED','FAILED')"),
        CheckConstraint("level IN ('Beginner','Intermediate','Advanced')"),
        UniqueConstraint("user_id", "request_key"),
        Index("ix_library", "user_id", "created_at", "id"),
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    request_key: Mapped[UUID]
    topic: Mapped[str]
    level: Mapped[str]
    title: Mapped[str]
    status: Mapped[str] = mapped_column(default="PENDING")
    stage: Mapped[str] = mapped_column(default="Queued")
    summary: Mapped[dict] = mapped_column(JSONB, default=dict)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class Chapter(Record):
    __tablename__ = "chapters"
    __table_args__ = (
        UniqueConstraint("lesson_id", "sequence"),
        CheckConstraint("sequence > 0"),
    )
    lesson_id: Mapped[UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE")
    )
    sequence: Mapped[int]
    title: Mapped[str]
    content: Mapped[dict] = mapped_column(JSONB)


class Scene(Record):
    __tablename__ = "scenes"
    __table_args__ = (
        UniqueConstraint("chapter_id", "sequence"),
        CheckConstraint("sequence > 0"),
    )
    chapter_id: Mapped[UUID] = mapped_column(
        ForeignKey("chapters.id", ondelete="CASCADE")
    )
    sequence: Mapped[int]
    spec: Mapped[dict] = mapped_column(JSONB)


class Conversation(Record):
    __tablename__ = "conversations"
    lesson_id: Mapped[UUID] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"), unique=True
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))


class Message(Record):
    __tablename__ = "messages"
    conversation_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), index=True
    )
    question: Mapped[str]
    reply: Mapped[dict] = mapped_column(JSONB)


class RateWindow(Base):
    __tablename__ = "rate_windows"
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    count: Mapped[int]
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class Upload(Record):
    __tablename__ = "uploads"
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    file_key: Mapped[str] = mapped_column(unique=True)
    file_type: Mapped[str]
    file_size: Mapped[int]
    extracted: Mapped[str]
