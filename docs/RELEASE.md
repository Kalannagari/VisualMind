# Render preview release

The Blueprint specifies one free Docker web service and one free PostgreSQL 17 database in Oregon. The image builds a static Next.js export and FastAPI serves it from the same origin. At startup the service applies Alembic migrations and starts one database-backed generation worker. Use a single instance with this entry point.

Connect the private Kalannagari/VisualMind repository to Render, create a Blueprint from main, review both Free plan selections and sync. Set OPENAI_API_KEY in the service environment to enable generated lessons. The studio and sample workspace can start before inference is configured. Set AI_BASE_URL and AI_MODEL for another compatible chat-completions provider. Use a vision-capable model for image learning. Configure S3_BUCKET, S3_REGION, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and optionally S3_ENDPOINT_URL in Render for private object storage. Grant only the required object put/delete permissions for this bucket. Provider and bucket usage have independent billing. Incomplete integrations return visible errors.

Render's free PostgreSQL database expires after 30 days, lacks managed backups and has a 1 GB limit. Free web services sleep when idle. This deployment is suitable for a preview. Review workspace bandwidth, build-minute and spend limits in Render. See https://render.com/docs/free for current terms.

## Release verification

GitHub Actions runs migrations in both directions against an isolated database, backend tests, frontend lint/type/build/tests, full browser journeys and the Docker build. The Blueprint selects automatic deploys after checks pass. Render polls /api/v1/ready to verify database access. Monitor structured request identifiers, response codes, generation duration, provider token totals and worker failure logs. Configure Render service notifications for deployment and availability changes.

After deployment check /health and /api/v1/ready. Register an account, create a text lesson, change scenes, pause playback, ask a question, upload a small readable PDF and reopen its saved lesson. Verify a separate signed-in account cannot open that lesson. Record the deployed commit and URL with the checks actually performed.

## Backup and recovery

Before schema changes or database expiry, use pg_dump --format=custom against the authorized source database. Restrict backup access, encrypt stored copies and record the matching application revision. The Blueprint disables external database connections by default. For an operator export, temporarily allow only the operator's IP, then remove the rule. Keep bucket backups or versioning for uploaded originals.

Restore into a separate empty PostgreSQL database with pg_restore --no-owner --no-acl. Run Alembic upgrade head and check login, lesson retrieval and uploaded-source associations against the matching private bucket before switching DATABASE_URL. To roll back an app, redeploy a known-good image compatible with the current schema. Review data impact before any schema downgrade.
Set AI_INPUT_USD_PER_MILLION and AI_OUTPUT_USD_PER_MILLION to the selected provider rates to log estimated generation costs alongside actual token counts.
