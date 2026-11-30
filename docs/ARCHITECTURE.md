# Architecture

The frontend uses Next.js, React and TypeScript. The deployed build is static and FastAPI serves it beside its REST API. Local Next.js development proxies /api/v1 to API_ORIGIN. This keeps browser cookies same-origin and provider keys on the server.

PostgreSQL stores accounts, hashed session tokens, idempotent lesson requests, chapter text, validated JSONB scene specifications, conversations, upload metadata and rate windows. Alembic owns schema changes. Object storage holds the original files. PDFs are parsed in a time-limited subprocess, images are decoded and resized before vision processing, and source content is passed as untrusted data.

A single in-process worker claims pending requests with PostgreSQL row locking. Its transactions publish actual stage changes. Chapter and scene writes commit atomically with completion. Failed visual planning preserves the text explanation, while failed explanation generation records a terminal failure. The worker detects stale processing leases after eight minutes. The browser observes progress through SSE and reloads the saved lesson when complete.

The provider protocol separates model calls from orchestration. Central prompts, bounded inputs, timeouts, two attempts and strict Pydantic validation constrain responses. Pydantic exports the scene JSON Schema used by the browser validator and generated TypeScript types. Eight registered scene types interpret a closed action vocabulary. Playback state is local to the current scene.

Passwords use Argon2id. Ownership checks scope lesson, question and upload operations. Session cookies contain random tokens whose digests are stored server-side. Requests have CSRF checks, bounded body sizes and database-backed rate limits. Deployed request logs omit URL queries, credentials and prompts.

The sample workspace is available without inference or login. User-created lessons require an account and a configured provider. Uploads also require a private S3-compatible bucket.
