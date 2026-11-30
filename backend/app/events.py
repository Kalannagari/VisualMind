import asyncio
import json
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

from app.access import identity
from app.lessons import owned

router = APIRouter()


@router.get("/api/v1/lessons/{lesson_id}/events")
def events(lesson_id: UUID, request: Request):
    def snapshot():
        with request.app.state.sessions() as db:
            user = identity(request, db)
            row = owned(db, user.id, lesson_id)
            return {"status": row.status, "stage": row.stage, "overview": row.summary.get("overview")}

    initial = snapshot()

    async def stream():
        data = initial
        last = None
        for _ in range(60):
            if await request.is_disconnected():
                return
            if data != last:
                yield "data: " + json.dumps(data) + "\n\n"
                last = data
            else:
                yield ": heartbeat\n\n"
            if data["status"] in ("FAILED", "COMPLETED"):
                return
            await asyncio.sleep(1)
            try:
                data = await run_in_threadpool(snapshot)
            except HTTPException:
                return

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
