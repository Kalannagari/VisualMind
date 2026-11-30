# API

All business endpoints use /api/v1. Open /docs for the live OpenAPI definitions. Mutating browser requests include X-VisualMind-Request: 1. The server uses a seven-day HttpOnly same-site session cookie. Set SECURE_COOKIES=true behind HTTPS.

| Method | Path | Result |
| --- | --- | --- |
| GET | /health or /api/v1/health | Process liveness |
| GET | /api/v1/ready | PostgreSQL SELECT 1, HTTP 503 on an outage |
| POST | /api/v1/auth/register or /api/v1/auth/login | Email and password, sets session |
| GET / POST | /api/v1/auth/me or /api/v1/auth/logout | Current identity or session revocation |
| POST | /api/v1/lessons | Topic, level, UUID request_key and optional upload_id. Returns HTTP 202. Reuse the key on network retries |
| GET | /api/v1/lessons | Owned library, limit 1–50 and offset, with has_more |
| GET / DELETE | /api/v1/lessons/{id} | Read a saved lesson or delete it with its chapters, scenes and conversation |
| GET | /api/v1/lessons/{id}/events | Server-sent status snapshots and heartbeats; reconnect for the latest persisted state |
| GET / POST | /api/v1/lessons/{id}/questions | Conversation history or contextual answer with optional validated quiz |
| POST | /api/v1/uploads | Multipart file up to 5 MiB. Returns ID, type and preview text |

Unauthorized requests return 401. Inaccessible lesson or upload IDs return 404. Invalid content uses 415 or 422, rate limits use 429 and unavailable dependencies use 503. Uploaded PDF input requires a readable text layer.
POST /api/v1/lessons/{id}/retry returns a failed lesson to the queue and rejects active or completed lessons.
