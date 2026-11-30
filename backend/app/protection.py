import logging
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from time import monotonic
from uuid import uuid4

from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from app.models import RateWindow

log = logging.getLogger("visualmind.http")


def allow(sessions, ip, path, limit):
    now = datetime.now(timezone.utc)
    group = "auth" if "/auth/" in path else "generation"
    key = sha256(f"{ip}:{group}:{int(now.timestamp()) // 60}".encode()).hexdigest()
    with sessions.begin() as db:
        db.execute(delete(RateWindow).where(RateWindow.expires_at < now))
        stmt = insert(RateWindow).values(
            key=key, count=1, expires_at=now + timedelta(minutes=2)
        )
        count = db.scalar(
            stmt.on_conflict_do_update(
                index_elements=["key"], set_={"count": RateWindow.count + 1}
            ).returning(RateWindow.count)
        )
        return count <= limit


async def protect(request: Request, call_next):
    start = monotonic()
    request_id = uuid4().hex
    if request.method in {
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
    } and request.url.path.startswith("/api/"):
        if (
            request.headers.get("x-visualmind-request") != "1"
            or request.headers.get("sec-fetch-site") == "cross-site"
        ):
            return JSONResponse({"detail": "Untrusted request."}, 403)
        try:
            size = int(request.headers.get("content-length", "0"))
        except ValueError:
            return JSONResponse({"detail": "Invalid request size."}, 400)
        if size > 6 * 1024 * 1024:
            return JSONResponse({"detail": "Request is too large."}, 413)
        try:
            limit = request.app.state.settings.requests_per_minute
            if not await run_in_threadpool(
                allow,
                request.app.state.sessions,
                request.client.host if request.client else "local",
                request.url.path,
                limit,
            ):
                return JSONResponse(
                    {"detail": "Too many requests. Try again shortly."},
                    429,
                    headers={"Retry-After": "60"},
                )
        except SQLAlchemyError:
            return JSONResponse({"detail": "Storage is temporarily unavailable."}, 503)
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["X-Frame-Options"] = "DENY"
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    log.info(
        "request id=%s method=%s status=%d duration_ms=%d",
        request_id,
        request.method,
        response.status_code,
        (monotonic() - start) * 1000,
    )
    return response
