FROM node:22-bookworm-slim AS web
WORKDIR /studio
COPY frontend/package*.json frontend/.npmrc ./
RUN npm ci
COPY frontend/ ./
ENV VISUALMIND_EXPORT=1 NEXT_TELEMETRY_DISABLED=1
RUN npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 STATIC_DIR=/srv/www
WORKDIR /srv/backend
COPY backend/pyproject.toml backend/requirements.lock ./
COPY backend/app ./app
RUN pip install --no-cache-dir -c requirements.lock . && useradd --create-home --uid 10001 studio
COPY backend/alembic.ini backend/serve.py ./
COPY backend/alembic ./alembic
COPY --from=web /studio/out /srv/www
USER studio
EXPOSE 8000
CMD ["python","serve.py"]
