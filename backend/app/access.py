from datetime import datetime, timedelta, timezone
from hashlib import sha256
from secrets import token_urlsafe

from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SessionToken, User

COOKIE = "visualmind_session"


def database(request: Request):
    with request.app.state.sessions() as session:
        yield session


def issue_session(db: Session, user: User, response: Response, secure: bool):
    raw = token_urlsafe(32)
    db.add(
        SessionToken(
            user_id=user.id,
            digest=sha256(raw.encode()).hexdigest(),
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
    )
    response.set_cookie(
        COOKIE,
        raw,
        max_age=604800,
        httponly=True,
        secure=secure,
        samesite="lax",
        path="/",
    )


def identity(request: Request, db: Session = Depends(database)) -> User:
    raw = request.cookies.get(COOKIE, "")
    user = db.scalar(
        select(User)
        .join(SessionToken)
        .where(
            SessionToken.digest == sha256(raw.encode()).hexdigest(),
            SessionToken.expires_at > datetime.now(timezone.utc),
        )
    )
    if user is None:
        raise HTTPException(401, "Sign in to access your lessons.")
    return user
