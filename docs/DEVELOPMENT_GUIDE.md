# Verification

Use a dedicated migrated PostgreSQL 17 database. Set TEST_DATABASE_URL explicitly to its SQLAlchemy URL. The tests write data and the CI migration round trip uses a disposable database.

From backend, install the locked constraints and test extras as described in the README. Run python -m alembic upgrade head, python -m alembic check and python -m pytest -q. Tests cover authentication, resource ownership, CSRF checks, rate limits, document decoding, S3 persistence through Moto, provider retries, conversation context, persistence, playback input validation and failure recovery.

From frontend, run npm ci, npm test, npm run lint, npm run build, npm run typecheck and npm run test:startup. Run npx playwright install chromium once. npm run test:e2e exercises the standalone studio and workspace preview at mobile and desktop widths.

For full browser integration on Windows, build the static frontend with VISUALMIND_EXPORT=1. From backend, set PYTHONPATH=. and run the virtual environment's python tests/browser_server.py. It listens only on loopback port 3199, uses TEST_DATABASE_URL, a local test inference endpoint and in-process test S3 storage. In another frontend terminal set VISUALMIND_E2E=1 and run npm run test:e2e. Set PLAYWRIGHT_CHANNEL=chrome to use an installed Google Chrome browser.

The integration journey registers a user, uploads a generated one-page PDF, submits a lesson, navigates synchronized scenes, plays and pauses, asks a quiz question, reopens the saved conversation and deletes the lesson. Provider doubles exercise the protocol and application behavior; educational accuracy and live vision quality require separate evaluation with the selected model.

## Contract changes

Edit backend/app/ai/scenes.py, run python export_scene.py from backend, then npm run schema:types from frontend. Commit the JSON Schema and regenerated TypeScript types together. Keep the renderer registry exhaustive and rerun the invalid-action and playback tests.

## Migrations

Autogenerate from SQLAlchemy models, review every generated revision and test both directions on a disposable database. Avoid downgrading live data without a backup and a reviewed restoration plan.
