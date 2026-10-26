FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.6 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
COPY fuentes ./fuentes
RUN uv sync --frozen --no-dev
ENV PATH="/app/.venv/bin:$PATH" CHURN_DATOS=/datos PYTHONUNBUFFERED=1
CMD ["churnalismo", "bucle", "--cada", "1800"]
