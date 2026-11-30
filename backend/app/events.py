import asyncio
import json
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.access import database, identity
from app.lessons import owned
from app.models import User

router = APIRouter()


@router.get("/api/v1/lessons/{lesson_id}/events")
def events(
    lesson_id: UUID,
    request: Request,
    db: Session = Depends(database, scope="function"),
    user: User = Depends(identity, scope="function"),
):
    owner_id = user.id
    owned(db, owner_id, lesson_id)

    def snapshot():
        with request.app.state.sessions() as current:
            row = owned(current, owner_id, lesson_id)
            return {"status": row.status, "stage": row.stage}

    async def stream():
        last = None
        for _ in range(60):
            if await request.is_disconnected():
                return
            data = await run_in_threadpool(snapshot)
            if data != last:
                yield "data: " + json.dumps(data) + "\n\n"
                last = data
            else:
                yield ": heartbeat\n\n"
            if data["status"] in ("FAILED", "COMPLETED"):
                return
            await asyncio.sleep(1)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
