from datetime import datetime, timezone
from hashlib import sha256

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field, SecretStr
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.access import COOKIE, database, identity, issue_session
from app.models import SessionToken, User

router = APIRouter(prefix="/api/v1/auth", tags=["Account"])
hasher = PasswordHasher(memory_cost=19456, time_cost=2, parallelism=1)
dummy = hasher.hash("unmatched-account")


class Credentials(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=10, max_length=128)


def signed_in(db, user, response, request):
    db.execute(
        delete(SessionToken).where(
            SessionToken.expires_at <= datetime.now(timezone.utc)
        )
    )
    issue_session(db, user, response, request.app.state.settings.secure_cookies)
    db.commit()
    return {"email": user.email}


@router.post("/register", status_code=201)
def register(
    data: Credentials,
    response: Response,
    request: Request,
    db: Session = Depends(database),
):
    user = User(
        email=str(data.email).lower(),
        password_hash=hasher.hash(data.password.get_secret_value()),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        raise HTTPException(409, "Unable to register with that email.") from None
    return signed_in(db, user, response, request)


@router.post("/login")
def login(
    data: Credentials,
    response: Response,
    request: Request,
    db: Session = Depends(database),
):
    user = db.scalar(select(User).where(User.email == str(data.email).lower()))
    try:
        hasher.verify(
            user.password_hash if user else dummy, data.password.get_secret_value()
        )
    except VerificationError:
        raise HTTPException(401, "Incorrect email or password.") from None
    if not user:
        raise HTTPException(401, "Incorrect email or password.")
    return signed_in(db, user, response, request)


@router.get("/me")
def me(user: User = Depends(identity)):
    return {"email": user.email}


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: Session = Depends(database)):
    raw = request.cookies.get(COOKIE, "")
    db.execute(
        delete(SessionToken).where(
            SessionToken.digest == sha256(raw.encode()).hexdigest()
        )
    )
    db.commit()
    response.delete_cookie(
        COOKIE,
        path="/",
        secure=request.app.state.settings.secure_cookies,
        httponly=True,
        samesite="lax",
    )
