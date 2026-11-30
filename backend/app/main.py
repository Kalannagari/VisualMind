import logging
from contextlib import asynccontextmanager
from threading import Event, Thread
from typing import Literal

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from app.ai.provider import ChatProvider
from app.auth import router as auth_router
from app.body_limit import BodyLimit
from app.config import Settings
from app.db import open_engine
from app.events import router as events_router
from app.generation import run_worker
from app.lessons import router
from app.protection import protect
from app.questions import router as question_router
from app.uploads import router as upload_router

logger = logging.getLogger("visualmind")


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Readiness(BaseModel):
    status: Literal["ready", "unavailable"]


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logging.basicConfig(
            level=logging.INFO, format="%(levelname)s %(name)s %(message)s"
        )
        engine = open_engine(config)
        app.state.engine = engine
        app.state.sessions = sessionmaker(bind=engine)
        app.state.provider = ChatProvider(config)
        stop = Event()
        worker = Thread(
            target=run_worker,
            args=(
                app.state.sessions,
                app.state.provider,
                stop,
                config.ai_scene_planning,
            ),
            daemon=True,
        )
        if settings is None:
            worker.start()
        try:
            yield
        finally:
            stop.set()
            if worker.is_alive():
                worker.join(timeout=4)
            engine.dispose()

    app = FastAPI(title="VisualMind", version="0.1.0", lifespan=lifespan)

    app.state.settings = config
    app.middleware("http")(protect)
    app.include_router(auth_router)
    app.include_router(upload_router)
    app.include_router(question_router)
    app.include_router(events_router)
    app.include_router(router)

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception):
        logger.error("Unhandled %s during %s", type(exc).__name__, request.method)
        return JSONResponse({"detail": "Internal server error"}, status_code=500)

    @app.get("/api/v1/capabilities")
    def capabilities():
        return {"uploads": bool(config.s3_bucket)}

    @app.get("/health")
    @app.get("/api/v1/health")
    def health() -> Health:
        return Health()

    @app.get("/api/v1/ready", responses={503: {"model": Readiness}})
    def ready(response: Response) -> Readiness:
        try:
            with app.state.engine.connect() as connection:
                connection.execute(text("SELECT 1")).scalar_one()
        except SQLAlchemyError:
            logger.warning("PostgreSQL readiness check failed")
            response.status_code = 503
            return Readiness(status="unavailable")
        return Readiness(status="ready")

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request: Request, exc: RequestValidationError):
        return JSONResponse(
            {"detail": "Invalid request. Check the supplied fields."}, 422
        )

    app.add_middleware(BodyLimit)
    if config.static_dir:
        app.mount(
            "/", StaticFiles(directory=config.static_dir, html=True), name="studio"
        )
    return app
