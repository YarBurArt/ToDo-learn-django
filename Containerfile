FROM docker.io/oven/bun:1.4.2 AS frontend
WORKDIR /src/muzk/frontend
COPY muzk/frontend/package.json muzk/frontend/bun.lock ./
RUN bun install --frozen-lockfile
COPY muzk/frontend/ ./
RUN bun run build

FROM registry.fedoraproject.org/fedora-minimal:latest

COPY --from=ghcr.io/astral-sh/uv:0.12.3 /uv /usr/bin/uv

ENV DJANGO_DB_PATH=/data/db.sqlite3

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN uv python install 3.15t --no-bin && uv sync --locked --no-dev && rm /usr/bin/uv

COPY entrypoint.sh ./
COPY muzk/ ./muzk/
COPY --from=frontend /src/muzk/static/frontend/ ./muzk/static/frontend/
RUN chmod +x entrypoint.sh

VOLUME /data
EXPOSE 8000

CMD ["./entrypoint.sh"]
