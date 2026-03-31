# =============================================================================
# SharedBrain B-OS — Optimized Multi-Stage Dockerfile
# =============================================================================
# Stage 1: builder  — install all Python dependencies into an isolated venv
# Stage 2: runtime  — minimal image, non-root user, copy venv only
# Stage 3: distroless (optional) — uncomment for extra-small production image
#
# Usage:
#   docker build -f deployment/Dockerfile . -t sharedbrain:latest
#   docker run -d -p 7420:7420 -p 7421:7421 -p 8080:8080 \
#              -v sharedbrain-data:/app/data \
#              sharedbrain:latest
#
# Kubernetes:
#   kubectl apply -f deployment/k8s/
# =============================================================================

# ── Stage 1: builder ──────────────────────────────────────────────────────────
FROM python:3.14-slim AS builder

WORKDIR /build

# System build deps (needed by some wheels: cryptography, psutil, lxml, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        gcc \
        libssl-dev \
        libffi-dev \
        curl \
        git \
    && rm -rf /var/lib/apt/lists/*

# Isolated virtualenv
RUN python -m venv /build/venv
ENV PATH="/build/venv/bin:$PATH"

# Upgrade pip + wheel first (cheaper layer — rarely changes)
RUN pip install --no-cache-dir --upgrade pip wheel setuptools

# Copy dependency manifests for better layer-cache utilization
COPY requirements.txt ./requirements.txt
COPY requirements/base.txt ./requirements/
COPY requirements/core.txt ./requirements/
COPY requirements/all.txt ./requirements/
COPY pyproject.toml ./pyproject.toml

# Install all runtime dependencies (pinned, reproducible)
RUN pip install --no-cache-dir -r requirements/core.txt

# Install project in editable mode (development) or production install
COPY . .
RUN pip install --no-cache-dir --no-deps -e . \
    || pip install --no-cache-dir --no-deps .

# Generate bytecode now (avoids cold-start penalty inside container)
RUN venv_python="/build/venv/bin/python" && \
    $venv_python -m compileall -q /app 2>/dev/null || true


# ── Stage 2: runtime ──────────────────────────────────────────────────────────
FROM python:3.14-slim AS runtime

# OCI labels (GitHub Container Registry reads these for display)
LABEL org.opencontainers.image.title="SharedBrain B-OS"
LABEL org.opencontainers.image.description="Constitutionalized Personal AI Infrastructure — Digital Life OS"
LABEL org.opencontainers.image.source="https://github.com/starlink-awaken/sharedbrain"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.version="9.0.0"

# Minimal runtime system deps — NO build tools, NO compilers, NO pip
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
        ca-certificates \
        tini \
        procps \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean -y \
    && rm -rf /var/cache/apt/archives/*

# Non-root user (principle of least privilege)
RUN groupadd --gid 1001 appgroup \
 && useradd  --uid 1001 --gid appgroup --shell /bin/bash --create-home appuser

WORKDIR /app

# Copy frozen virtualenv from builder (the key multi-stage optimization)
COPY --from=builder /build/venv /app/venv

# Copy application source (code, configs — NOT the builder's site-packages)
COPY --chown=appuser:appuser . /app

# Persistent data directories (should be mounted as volumes in production)
RUN mkdir -p /app/data /app/logs /app/config \
 && chown -R appuser:appuser /app/data /app/logs /app/config

# ── Environment variables ───────────────────────────────────────────────────────
ENV PATH="/app/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONOPTIMIZE=2 \
    BOS_HEALTH_PORT=8080 \
    BOS_API_PORT=7420 \
    BOS_MCP_PORT=7421 \
    BOS_ROOT=/app/data

USER appuser

# ── Ports ─────────────────────────────────────────────────────────────────────
# 7420 — FastAPI RPC / session-management API  (BOS_API_PORT)
# 7421 — MCP Server                            (BOS_MCP_PORT)
# 8080 — Health / metrics / readiness          (BOS_HEALTH_PORT)
EXPOSE 7420 7421 8080

# ── Health check ──────────────────────────────────────────────────────────────
# Lightweight /health/simple returns {"status":"ok"} in < 50 ms
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8080/health/simple || exit 1

# ── Init (handles SIGTERM gracefully) ────────────────────────────────────────
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["python", "bin/bos_daemon/main.py"]


# ── Optional Stage 3: Distroless (uncomment for production) ────────────────────
# FROM gcr.io/distroless/python3-debian12@sha256:... AS distroless
# COPY --from=builder /build/venv/lib/python3.13/site-packages /app/venv/lib/python3.13/site-packages
# COPY --from=builder /app/venv/bin/python /app/venv/bin/python3.13 /app/venv/bin/
# COPY --chown=nonroot:nonroot . /app
# WORKDIR /app
# USER nonroot
# EXPOSE 7420 7421 8080
# HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
#     CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health/simple')"]
# CMD ["python", "bin/bos_daemon/main.py"]
