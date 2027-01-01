# Silkylune Production Dockerfile
# Supports both PostgreSQL (via DATABASE_URL — survives every redeploy on Render)
# and SQLite (via SILKYLUNE_DB_PATH on a mounted persistent disk at /data).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SILKYLUNE_ENV=production \
    SILKYLUNE_HOST=0.0.0.0 \
    SILKYLUNE_PORT=8000 \
    SILKYLUNE_DB_PATH=/data/silkylune.db \
    SILKYLUNE_COOKIE_SECURE=true \
    SILKYLUNE_TRUST_PROXY_HEADERS=true

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Create a non-root user and optional persistent data directory for SQLite
RUN groupadd --system silkylune && useradd --system --gid silkylune --home /app silkylune \
    && mkdir -p /data \
    && chown -R silkylune:silkylune /data /app

COPY --chown=silkylune:silkylune silkylune ./silkylune
COPY --chown=silkylune:silkylune run.py ./run.py

USER silkylune

VOLUME ["/data"]
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.environ.get('PORT') or os.environ.get('SILKYLUNE_PORT', '8000'); urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=3)"

CMD ["python", "run.py"]
