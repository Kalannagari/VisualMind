from starlette.responses import JSONResponse


class BodyLimit:
    """Bound bodies even for clients using chunked transfer encoding."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in {"POST", "PATCH", "PUT"}:
            return await self.app(scope, receive, send)
        limit = 6 * 1024**2 if scope["path"] == "/api/v1/uploads" else 65536
        chunks = []
        length = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            block = message.get("body", b"")
            length += len(block)
            if length > limit:
                return await JSONResponse({"detail": "Request is too large."}, 413)(
                    scope, receive, send
                )
            chunks.append(block)
            if not message.get("more_body"):
                break
        body = b"".join(chunks)
        consumed = False

        async def replay():
            nonlocal consumed
            if consumed:
                return await receive()
            consumed = True
            return {"type": "http.request", "body": body, "more_body": False}

        await self.app(scope, replay, send)
