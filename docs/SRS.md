# VisualMind requirements and verification scope

The [implementation roadmap](IMPLEMENTATION_ROADMAP.md) defines all ten phases. VisualMind accepts learning questions, code or mathematical text at beginner, intermediate and advanced levels. Saved explanations contain objectives, chapters, steps, examples, takeaways and declarative scenes. Users can replay scenes, control speed and ask contextual follow-ups without losing playback position.

| Phase | Implementation and acceptance evidence |
| --- | --- |
| 1 Foundation | FastAPI and Next.js startup, environment validation, PostgreSQL readiness and migrations |
| 2 UI | Responsive studio, composer, preferences, sample workspace and processing stages tested at desktop and mobile widths |
| 3 Lessons | Owner-scoped CRUD, pagination, idempotency and status transitions tested on PostgreSQL |
| 4 AI | Input analysis, structured explanation, typed validation, timeout and provider failure handling. A live provider with available quota is needed for model-quality verification |
| 5 Animation | Eight registered visual types, schema and reference checks, controlled actions, playback, keyboard controls and reduced-motion support |
| 6 Workspace | Persisted chapters, real progress events, scene navigation, synchronized explanations and text fallbacks |
| 7 Follow-ups | Bounded recent history, current scene and chapter context, simpler/detail/example requests, validated quizzes |
| 8 Accounts and files | Argon2id, revocable HTTP-only sessions, ownership, CSRF, throttling, private S3 uploads, readable PDFs, UTF-8 text and vision-capable image inputs |
| 9 Reliability | Unit, API, browser and database tests, interrupted-job handling, safe errors, request and provider telemetry |
| 10 Release | Non-root image, CI checks, free Render Blueprint and operator recovery guide. Release acceptance requires an actual deployed URL and live smoke tests |

Limits include eight visual elements and sixteen actions per scene, six chapters per explanation, 8,000 characters per typed request, and 5 MiB per upload. PDFs must have a text layer, at most 30 pages and at most 7,500 extracted characters. Images use a vision-capable provider after local validation. The sample workspace is independent of live AI.
