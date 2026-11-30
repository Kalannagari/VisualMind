"""Start the single-instance Render preview after applying the reviewed migrations."""

import os

import uvicorn
from alembic import command
from alembic.config import Config


def main():
    url = os.environ.get("DATABASE_URL", "")
    for scheme in ("postgres://", "postgresql://"):
        if url.startswith(scheme):
            os.environ["DATABASE_URL"] = "postgresql+psycopg://" + url[len(scheme) :]
            break
    command.upgrade(Config("alembic.ini"), "head")
    uvicorn.run(
        "app.main:create_app",
        factory=True,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        access_log=False,
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()
