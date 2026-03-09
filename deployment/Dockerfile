# =============================================================================
# SharedBrain B-OS — Multi-Stage Dockerfile
# =============================================================================
# Stage 1: builder  — install all Python dependencies into a venv
# Stage 2: runtime  — minimal image, non-root user, copy venv only
# =============================================================================

# ── Stage 1: builder ──────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# System build deps (needed by some wheels, e.g. cryptography, psutil)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        gcc \
        libssl-dev \
        libffi-dev \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Create isolated virtualenv in /build/venv
RUN python -m venv /build/venv
ENV PATH="/build/venv/bin:$PATH"

# Upgrade pip/wheel first
RUN pip install --no-cache-dir --upgrade pip wheel setuptools

# Copy dependency manifests (cheaper layer cache)
COPY requirements.txt requirements/core.txt requirements/
COPY requirements.txt ./requirements.txt
COPY pyproject.toml ./pyproject.toml

# Install core runtime dependencies
RUN pip install --no-cache-dir -r requirements/core.txt

# Install the project itself (no dev extras)
COPY . .
RUN pip install --no-cache-dir --no-deps -e .


# ── Stage 2: runtime ──────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL org.opencontainers.image.title="SharedBrain B-OS"
LABEL org.opencontainers.image.description="Digital Life Operating System — B-OS Daemon"
LABEL org.opencontainers.image.version="5.4.1"

# Minimal runtime system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Non-root user
RUN groupadd --gid 1001 appuser \
 && useradd  --uid 1001 --gid appuser --shell /bin/bash --create-home appuser

WORKDIR /app

# Copy virtualenv from builder
COPY --from=builder /build/venv /app/venv

# Copy application source
COPY --chown=appuser:appuser . /app

# Persistent data directories (will be mounted as volumes in production)
RUN mkdir -p /app/data /app/logs \
 && chown -R appuser:appuser /app/data /app/logs

# Use venv Python
ENV PATH="/app/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    BOS_HEALTH_PORT=8080 \
    BOS_API_PORT=7420 \
    BOS_MCP_PORT=7433

USER appuser

# ── Ports ─────────────────────────────────────────────────────────────────────
# 7420 — FastAPI RPC / session-management API  (BOS_API_PORT)
# 7433 — MCP Server                            (BOS_MCP_PORT)
# 8080 — Health / metrics / readiness          (BOS_HEALTH_PORT)
EXPOSE 7420 7433 8080

# ── Health check ──────────────────────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# ── Entry point ───────────────────────────────────────────────────────────────
CMD ["python", "bin/bos_daemon/main.py"]
