# VisualMind

VisualMind turns learning requests into structured chapters and interactive visual scenes. Start at the studio, create an account, enter a question or attach a supported document, then explore the lesson and ask contextual follow-ups. An orbital-motion sample is available at /preview without credentials.

## Local development on Windows

Use Python 3.12, Node 22 and PostgreSQL 17. Copy .env.example to .env, set a random local database password and use its URL-encoded value in DATABASE_URL. Configure an inference provider with available quota. For uploads, configure an S3-compatible bucket and supply its credentials to the backend process through the usual AWS environment or credentials file.

From the repository root in PowerShell:

```powershell
docker compose up -d --wait db
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -c requirements.lock ".[test]"
.\.venv\Scripts\python -m alembic upgrade head
.\.venv\Scripts\python -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

From a second terminal:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev -- --hostname 127.0.0.1
```

Open the [studio](http://localhost:3000), [sample workspace](http://localhost:3000/preview), or [API reference](http://127.0.0.1:8000/docs). The backend also accepts an existing PostgreSQL instance via DATABASE_URL.

[Architecture](docs/ARCHITECTURE.md) · [API](docs/API_SPECIFICATION.md) · [Testing](docs/DEVELOPMENT_GUIDE.md) · [Render deployment and recovery](docs/RELEASE.md) · [Roadmap](docs/IMPLEMENTATION_ROADMAP.md)
