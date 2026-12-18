# Local demo images: the API (target "api") and the analyst web app (target "web").
# Base images are pinned by digest. See docs/runbooks/docker.md.
FROM python:3.11-slim-bookworm@sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1 AS api
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
RUN pip install --no-cache-dir uv==0.9.26
WORKDIR /app
COPY pyproject.toml uv.lock ./
# Dependencies first, so a source change does not reinstall them. Rule scoring needs no ML extra.
RUN uv sync --locked --no-install-project --no-cache
COPY src ./src
COPY ml ./ml
COPY data_pipeline ./data_pipeline
RUN uv sync --locked --no-editable --no-cache
RUN useradd --system --no-create-home --uid 10001 sentinel
USER sentinel
ENV PATH="/app/.venv/bin:$PATH" SENTINEL_MODE=local SENTINEL_INVESTIGATOR=deterministic
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]
CMD ["python", "-m", "uvicorn", "sentinel.api:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

FROM node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070 AS web-build
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY web ./
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.28-alpine@sha256:7377697a821c131a924a7105fafbe7414db4e9fcc77a6f08f776f33f141ec3f8 AS web
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=web-build /web/dist /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/"]
