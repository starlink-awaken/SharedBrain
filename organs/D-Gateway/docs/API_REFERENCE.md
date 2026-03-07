---
Type: Document
Status: ACTIVE
Authority: organs/D-Gateway/AGENTS.md
---
# D-Gateway API Reference

> **Version:** 1.0.0  |  **Layer:** L3  |  **Owner:** SharedBrain  
> **Authority:** `nucleus/Z-Spore/dna/organ-contract-v1.md`

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Authentication](#authentication)
3. [API Endpoints](#api-endpoints)
4. [Error Code Reference](#error-code-reference)
5. [Deployment & Configuration](#deployment--configuration)
6. [Request / Response Envelope](#request--response-envelope)

---

## Architecture Overview

D-Gateway is the single controlled entry-point for all external and inter-node HTTP traffic entering the SharedBrain system. Requests flow through a layered pipeline before reaching organ handlers:

```
Client Request
      │
      ▼
┌─────────────────────┐
│  CORS Middleware     │  Validates / injects CORS headers
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Error Middleware    │  Catches unhandled exceptions → 500 JSON
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Request Logging     │  Structured log per request (method, path,
│  Middleware          │  status, latency, trace_id)
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Rate Limiter        │  Token-bucket per (client_ip, route_path)
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Auth / OAuth2       │  Bearer JWT validation via OAuth2Server
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Scope Check         │  Verifies token scopes ⊇ route.scopes
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Route Handler       │  Organ-specific business logic
│  (Organs)            │
└─────────────────────┘
```

### Key Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `APIGateway` | `organs/api_gateway.py` | HTTP routing, middleware, auth |
| `OAuth2Server` | `organs/oauth2_server.py` | JWT issuance & validation |
| `RateLimiter` | `organs/rate_limiter.py` | Token-bucket rate limiting |
| `SoulHandshake` | `organs/soul_handshake.py` | P2P node authentication |
| `WSServer` | `organs/ws_server.py` | WebSocket event streaming |
| `FederationRouter` | `organs/federation_router.py` | Cross-node task routing |
| `MCPServer` | `mcp_server/server.py` | MCP protocol bridge |

---

## Authentication

### OAuth2 Bearer Token

Protected endpoints require an `Authorization: Bearer <token>` header.

Tokens are issued by the built-in OAuth2Server using the **Client Credentials** or **Authorization Code** grant. Tokens are JWT-signed with the `SECRET_KEY` environment variable.

```http
POST /oauth2/token HTTP/1.1
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&client_id=<id>&client_secret=<secret>&scope=read+write
```

### Cluster Key (Node-to-Node)

Internal endpoints (`/api/v1/tasks/dispatch`, `/api/v1/memory/fact_graph`) use a shared
cluster key set via the `BOS_CLUSTER_KEY` environment variable:

```http
Authorization: Bearer <BOS_CLUSTER_KEY_VALUE>
```

The comparison is always performed with `hmac.compare_digest` to prevent timing attacks.

---

## API Endpoints

### System / Health

#### `GET /health`

Returns gateway health status and live metrics.

- **Auth required:** No
- **Response:** `200 OK`

```json
{
  "status": "ok",
  "version": "1.0.0",
  "uptime_seconds": 3600.5,
  "routes": 5,
  "metrics": {
    "requests_total": 1024,
    "requests_ok": 980,
    "requests_error": 10,
    "requests_rate_limited": 24,
    "requests_unauthorized": 10,
    "requests_forbidden": 0,
    "auth_token_validated": 970,
    "auth_token_invalid": 10
  },
  "components": {
    "oauth2_server": "ok",
    "rate_limiter": "ok"
  }
}
```

---

### P2P / Cluster

#### `POST /api/v1/handshake`

Soul Handshake protocol for P2P node authentication.

- **Auth required:** No (uses embedded cluster key in body)
- **Request body:**

```json
{
  "node_id": "node-abc123",
  "cluster_key": "<BOS_CLUSTER_KEY_VALUE>",
  "timestamp": 1700000000
}
```

- **Response `200`:**

```json
{
  "success": true,
  "message": "Handshake verified",
  "data": { "node_id": "node-abc123", "accepted": true }
}
```

- **Response `401`:** `auth_failed` — cluster key mismatch or missing.
- **Response `500`:** `internal_error` — unexpected server error.

---

#### `POST /api/v1/tasks/dispatch`

Receive a task delegated from a remote node.

- **Auth required:** `Authorization: Bearer <BOS_CLUSTER_KEY>` (cluster key)
- **Request body:**

```json
{
  "task_id": "task-xyz",
  "intent": "summarize_document",
  "payload": { "url": "https://..." }
}
```

- **Response `200`:**

```json
{
  "success": true,
  "message": "OK",
  "data": {
    "status": "COMPLETED",
    "result": "...",
    "task_id": "task-xyz"
  }
}
```

- **Response `401`:** `auth_failed` — invalid cluster key.
- **Error codes:** `AUTH_FAILED`, `INTERNAL_ERROR`

---

#### `GET /api/v1/memory/fact_graph`

Federated FactGraph query across nodes.

- **Auth required:** `Authorization: Bearer <BOS_CLUSTER_KEY>` (cluster key)
- **Query parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `entity` | `string` | Root entity for subgraph query |

- **Response `200`:**

```json
{
  "success": true,
  "data": {
    "nodes": [...],
    "edges": [...]
  }
}
```

- **Response `401`:** `AUTH_FAILED`
- **Response `500`:** `INTERNAL_ERROR`

---

#### `GET /api/v1/swarm/nodes`

List active P2P swarm nodes known to this node's registry.

- **Auth required:** No
- **Response `200`:**

```json
{
  "success": true,
  "data": {
    "nodes": [
      { "node_id": "node-abc", "host": "10.0.0.1", "port": 8080, "status": "active" }
    ]
  }
}
```

---

## Error Code Reference

All error responses follow this envelope:

```json
{
  "status": "error",
  "error_code": "AUTH_FAILED",
  "message": "Human-readable description",
  "trace_id": "abc123def456",
  "success": false
}
```

### HTTP Status → Error Codes

| HTTP Status | `error_code` | Description |
|-------------|-------------|-------------|
| `400` | `BAD_REQUEST` | Malformed request body or missing required fields |
| `400` | `INVALID_INPUT` | Input validation failed (e.g. path param contains forbidden chars) |
| `401` | `AUTH_FAILED` | Authentication failed — invalid or missing credentials |
| `401` | `MISSING_TOKEN` | Bearer token absent from `Authorization` header |
| `401` | `INVALID_TOKEN` | Token signature invalid or malformed JWT |
| `401` | `TOKEN_EXPIRED` | JWT has passed its expiry (`exp` claim) |
| `401` | `TOKEN_REVOKED` | Token has been explicitly revoked |
| `403` | `INSUFFICIENT_SCOPE` | Authenticated but token lacks required OAuth2 scope |
| `403` | `FORBIDDEN` | Generic authorization denial |
| `404` | `NOT_FOUND` | No route matches the requested path |
| `429` | `RATE_LIMIT_EXCEEDED` | Token-bucket exhausted for this client/route |
| `500` | `INTERNAL_ERROR` | Unhandled server-side exception |
| `503` | `SERVICE_UNAVAILABLE` | Downstream organ unreachable |

### OAuth2-Specific Error Codes

| `error_code` | Trigger |
|-------------|---------|
| `INVALID_CLIENT` | Unknown `client_id` or wrong `client_secret` |
| `CLIENT_INACTIVE` | OAuth2 client has been disabled |
| `INVALID_SCOPE` | Requested scope not permitted for this client |
| `INVALID_GRANT` | Refresh token invalid or already consumed |
| `UNSUPPORTED_GRANT_TYPE` | `grant_type` not in `[client_credentials, authorization_code, refresh_token]` |

---

## Deployment & Configuration

### Required Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `SECRET_KEY` | JWT signing secret — **REQUIRED in production**. Absence raises `ValueError`. | `s3cr3t-256-bit-key` |
| `BOS_CLUSTER_KEY` | Shared secret for node-to-node auth. **REQUIRED**. Absence raises `ValueError`. | `cluster-shared-secret` |
| `BOS_NODE_ID` | Unique identifier for this node (defaults to hostname) | `bos-node-01` |
| `BOS_ROOT` | Filesystem root of the SharedBrain repo (for dynamic organ loading) | `/opt/sharedbrain` |

### Optional Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OAUTH2_CLIENT_ID` | — | Pre-registered OAuth2 client ID |
| `OAUTH2_CLIENT_SECRET` | — | Pre-registered OAuth2 client secret |
| `OAUTH2_SCOPE` | `read write` | Default OAuth2 scopes |
| `GATEWAY_HOST` | `0.0.0.0` | Listen host |
| `GATEWAY_PORT` | `8080` | Listen port |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |

### Security Checklist

- [ ] `SECRET_KEY` set to a cryptographically random 256-bit value
- [ ] `BOS_CLUSTER_KEY` rotated regularly (recommend 90-day rotation)
- [ ] TLS termination at load-balancer or reverse proxy (NGINX / Caddy)
- [ ] `CORS_ORIGINS` restricted to known front-end domains in production
- [ ] Rate limits tuned per environment

### Logging

D-Gateway emits structured log lines:

```
2024-01-15 12:34:56,789 organs.D_Gateway.organs.api_gateway INFO POST /api/v1/tasks/dispatch - 200 - 4.23ms [trace_id=abc123]
```

Set log level via standard Python `logging` configuration or the `LOG_LEVEL` env var.

---

*Auto-generated from source: `organs/D-Gateway/organs/api_gateway.py` v1.0.0*

---

## Performance Tuning

This section documents recommended settings for production deployments.

### Worker Count

Run the gateway behind a process supervisor (e.g. Gunicorn + `aiohttp.GunicornWebWorker`)
and set the worker count with the formula:

```
workers = min(32, os_cpu_count + 4)
```

This follows the same heuristic used by Gunicorn's `--workers` default and keeps
the process pool from over-subscribing the host CPU on containers with capped
CPU shares.

### SQLite WAL Mode (MCP Queue)

The NKS-MCP bridge uses SQLite as a durable message queue.  The schema is
created with **WAL (Write-Ahead Log)** mode enabled:

```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
```

WAL mode allows one writer and multiple concurrent readers without blocking.
This is critical when the gateway fan-outs tasks to multiple organ readers
simultaneously.  Do **not** change `journal_mode` to `DELETE` in production —
it reintroduces the reader/writer lock contention that WAL eliminates.

### Rate Limiter Defaults

The token-bucket rate limiter is configured per-route via `RateLimitConfig`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_requests` | 100 | Bucket capacity (burst ceiling) |
| `window_seconds` | 60 | Refill window in seconds |
| `refill_rate` | `max_requests / window_seconds` | Tokens added per second |

For high-traffic public endpoints, tune `max_requests` upward in proportion
to expected peak RPS.  For internal node-to-node routes (cluster key auth),
rate limiting is typically disabled entirely.

### Memory Footprint per Connection

| Component | Per-connection overhead |
|-----------|------------------------|
| aiohttp request object | ~4 KB |
| JWT validation cache entry | ~256 B |
| Rate-limiter bucket | ~64 B |
| Sliding latency window (1 000 samples) | ~8 KB (shared, not per-connection) |

Total steady-state overhead per concurrent request is approximately **4–6 KB**.
At 1 000 concurrent connections this amounts to roughly **5 MB** of working set,
well within the default container memory limit of 512 MB.

### Latency Percentiles

`APIGateway.health_check()` exposes `latency_p50_ms` and `latency_p95_ms`
computed from a sliding window of the **last 1 000 requests**.  Use these
values to drive SLO alerting:

- p50 > 50 ms → investigate upstream organ latency
- p95 > 200 ms → scale worker count or add caching layer

### Connection Pool (httpx)

`CrossNodeRouter` uses `httpx.AsyncClient` with a default connection pool of
100 keep-alive connections and a 30 s request timeout.  For clusters with >50
peer nodes, increase the pool size:

```python
limits = httpx.Limits(max_connections=200, max_keepalive_connections=50)
async with httpx.AsyncClient(timeout=30.0, limits=limits) as client:
    ...
```

### Retry Policy

`CrossNodeRouter.dispatch_to_remote` wraps outbound HTTP calls in
`_retry_with_backoff(max_retries=3, base_delay=0.1)`.  Back-off schedule:

| Attempt | Delay before retry |
|---------|--------------------|
| 1 → 2 | 100 ms |
| 2 → 3 | 200 ms |
| 3 (final) | raises exception |

Only `ConnectionError` and `TimeoutError` are retried; HTTP 4xx/5xx responses
from the remote node are **not** retried (they indicate application-level
errors, not transient network failures).

---

## Authentication Flow

### Overview

D-Gateway uses two parallel authentication paths:

```
┌──────────────────────────────────────────────────────────────────────┐
│                    D-Gateway Authentication Flow                      │
└──────────────────────────────────────────────────────────────────────┘

External / User-Facing Endpoints
─────────────────────────────────
  Client                 Gateway                OAuth2Server
    │                       │                       │
    │  POST /oauth2/token    │                       │
    │  (client_id+secret)   │                       │
    │──────────────────────>│                       │
    │                       │  issue_token()        │
    │                       │──────────────────────>│
    │                       │   rate-limit check    │
    │                       │   verify_secret()     │
    │                       │   (constant-time)     │
    │                       │<──────────────────────│
    │   JWT Bearer Token     │                       │
    │<──────────────────────│                       │
    │                       │                       │
    │  GET /api/v1/...       │                       │
    │  Authorization: Bearer <jwt>                  │
    │──────────────────────>│                       │
    │                       │  validate_token()     │
    │                       │  (jwt.decode)         │
    │                       │  scope check          │
    │                       │                       │
    │   200 OK / 401/403    │                       │
    │<──────────────────────│                       │

Internal Node-to-Node Endpoints
────────────────────────────────
  Node A                 Gateway (Node B)
    │                       │
    │  POST /api/v1/tasks/dispatch
    │  Authorization: Bearer <BOS_CLUSTER_KEY>
    │──────────────────────>│
    │                       │  hmac.compare_digest()
    │                       │  (constant-time, prevents timing attacks)
    │                       │
    │   200 OK / 401        │
    │<──────────────────────│
```

### JWT Token Lifecycle

1. Client calls `POST /oauth2/token` with `client_id` + `client_secret`.
2. OAuth2Server validates credentials using `secrets.compare_digest` (timing-safe).
3. If ≥5 failures occur within 60 s, `429 rate_limit_exceeded` is returned.
4. On success, a signed JWT is issued with configurable expiry (default: 3600 s).
5. Client includes the token as `Authorization: Bearer <jwt>` on subsequent requests.
6. Gateway validates the JWT signature and expiry on every protected request.
7. Expired tokens return `401 token_expired`. Revoked tokens return `401 token_revoked`.

---

## Troubleshooting Guide

### `401 Unauthorized`

| Cause | Resolution |
|-------|------------|
| Token expired | Re-authenticate to get a new token. Check `exp` claim in JWT payload. |
| `SECRET_KEY` mismatch | Ensure `SECRET_KEY` env var is identical on all gateway instances. |
| Missing `Authorization` header | Add `Authorization: Bearer <token>` to every protected request. |
| Token revoked | The token was explicitly revoked. Re-authenticate. |
| Cluster key wrong | Verify `BOS_CLUSTER_KEY` env var matches on sender and receiver nodes. |

### `429 Too Many Requests` (Auth Rate Limit)

The OAuth2 endpoint enforces a **5 failures / 60 seconds** sliding window per `client_id`.

**Recommended strategy**: Exponential backoff with jitter.

```python
import time, random

def issue_token_with_retry(client_id, secret, max_attempts=5):
    for attempt in range(max_attempts):
        resp = requests.post("/oauth2/token", data={...})
        if resp.status_code != 429:
            return resp
        wait = (2 ** attempt) + random.uniform(0, 1)
        time.sleep(wait)
    raise RuntimeError("Rate limit exceeded after retries")
```

### `503 Service Unavailable`

The circuit breaker for a downstream federation node has tripped.

1. Check `/health` endpoint — look for `"degraded"` component status.
2. Inspect gateway logs for `CircuitBreaker` entries with the affected node URL.
3. The circuit will auto-recover after the configured cool-down window.
4. To force reset, restart the gateway (circuit state is in-memory).

### `500 Internal Server Error`

1. Extract the `trace_id` from the response body (if present).
2. Search gateway logs for that `trace_id` — the stack trace will be adjacent.
3. Common causes:
   - `BOS_CLUSTER_KEY` rotation mid-flight (re-deploy all nodes simultaneously).
   - Downstream organ unreachable (check network connectivity).
   - Out-of-memory (increase container memory limit).

---

## Deployment Checklist

### Required Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `BOS_CLUSTER_KEY` | Shared secret for node-to-node auth | `$(openssl rand -hex 32)` |
| `SECRET_KEY` | JWT signing secret | `$(openssl rand -hex 32)` |
| `BOS_GATEWAY_HOST` | Listen address | `0.0.0.0` |
| `BOS_GATEWAY_PORT` | Listen port | `9000` |

### Optional Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BOS_METRICS_PORT` | `9001` | Prometheus scrape port |
| `BOS_LOG_LEVEL` | `INFO` | Log verbosity (`DEBUG`/`INFO`/`WARNING`/`ERROR`) |
| `BOS_NODE_ID` | hostname | Unique identifier for this gateway instance |

### Health & Observability Endpoints

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/health` | `GET` | None | Returns `{"status": "ok"}` or `{"status": "degraded"}` (HTTP 200 / 503) |
| `/metrics` | `GET` | None | Prometheus text exposition format |

**Example health check:**
```bash
curl -sf http://localhost:9000/health | python3 -m json.tool
```

**Example metrics scrape:**
```bash
curl -s http://localhost:9000/metrics
# bos_gateway_requests_total 1234
# bos_gateway_errors_total 5
# bos_gateway_uptime_seconds 3600.0
```

### Log Level Guidance

| Level | When to Use |
|-------|-------------|
| `DEBUG` | Local development only — logs JWT claims, route matches, rate-limit state. |
| `INFO` | Production default — logs request method, path, status, and latency. |
| `WARNING` | Reduced noise environments — only errors and degraded states. |
| `ERROR` | Minimal logging — only unhandled exceptions. |

### Docker Compose Quick-Start

```bash
# Generate secrets (run once, store securely)
export BOS_CLUSTER_KEY=$(openssl rand -hex 32)
export SECRET_KEY=$(openssl rand -hex 32)

# Start the gateway
cd organs/D-Gateway/deploy
docker compose up -d

# Verify health
curl -sf http://localhost:9000/health
```

See `organs/D-Gateway/deploy/docker-compose.yml` for the full service definition.

---

## Incident Response Runbook

### Circuit Breaker Trips (503 Upstream Unavailable)

**Symptoms**: `{"error_code": "UPSTREAM_UNAVAILABLE"}` from federation endpoints; circuit breaker `OPEN`.

**Diagnosis**:
```bash
curl http://localhost:9000/health | jq '.components'
# Look for: "federation_router": {"status": "degraded", "open_circuits": ["node-1"]}
```

**Resolution**:
1. Identify the failing node: `GET /health` → `components.federation_router.open_circuits`
2. Check downstream node: `curl http://<node-endpoint>/health`
3. Circuit auto-recovers after 30s (HALF-OPEN probe). To force-close: restart gateway.
4. If recurring: check network stability between nodes; increase `failure_threshold` in `FederationRouter`.

---

### High Latency (p95 > 500ms)

**Symptoms**: Slow API responses; `latency_p95_ms` in `/health` exceeds SLO.

**Diagnosis**:
```bash
curl http://localhost:9001/metrics | grep latency
# bos_gateway_latency_p95_ms <value>
```

**Resolution**:
1. Check OAuth2 token validation time — if >100ms, cache validation results in memory
2. Check federation dispatch latency — reduce `_DISPATCH_TIMEOUT_SECONDS` if upstream is fast
3. Scale horizontally: `docker-compose up --scale bos-gateway=3`
4. Connection pool tuning: set `httpx.AsyncClient(limits=httpx.Limits(max_connections=100, max_keepalive_connections=20))`

---

### Authentication Failures Spike (401/403)

**Symptoms**: High rate of 401 responses; auth rate limit triggers (429).

**Diagnosis**:
```bash
curl http://localhost:9001/metrics | grep -E 'auth|error'
```

**Resolution**:
1. Check `SECRET_KEY` env var matches token issuer — mismatched keys cause all JWT validations to fail
2. If `BOS_CLUSTER_KEY` rotated: update all nodes simultaneously to prevent split-brain auth failures
3. Rate limit triggered (429): wait 60s window reset; increase `max_failures` in `OAuth2Server._check_auth_rate_limit` if legitimate traffic is being blocked
4. Revoked tokens: check `OAuth2Server._revoked_tokens` set; restart clears revocations (no persistence)

---

### Memory Growth

**Symptoms**: Gateway process memory grows unboundedly.

**Root cause candidates**:
- `_auth_failures` dict grows with unique client IDs (no eviction). Fix: add periodic cleanup every N requests.
- `_revoked_tokens` set grows per token revocation. Fix: tokens expire naturally — add TTL-based cleanup.
- WebSocket connections not properly disconnected. Check: `GET /health` → `components.ws_server.active_connections`


---

## Security Hardening Guide

### Secret Rotation Procedure

**BOS_CLUSTER_KEY rotation** (zero-downtime):
1. Generate new key: `python3 -c "import secrets; print(secrets.token_urlsafe(64))"`
2. Update secret on secondary nodes first, then primary (10-min rolling window)
3. Restart each gateway node after key update (key read once at startup)
4. Verify with: `curl -H "Authorization: Bearer <new-key>" http://localhost:9000/api/v1/handshake`

**SECRET_KEY (JWT signing key) rotation**:
1. Generate new key: `python3 -c "import secrets; print(secrets.token_hex(32))"`
2. Update env var and restart — all existing JWTs issued with old key will fail validation
3. Force re-authentication for all clients after rotation
4. Coordinate with OAuth2 clients to obtain new tokens before rotation

**Client Secret rotation** (per OAuth2 client):
1. Register new client with rotated secret: `POST /api/v1/oauth2/clients`
2. Migrate clients to new credentials
3. Revoke old tokens: `POST /api/v1/oauth2/revoke`

---

## Connection Pool Tuning

### httpx Connection Pool

Configure in `cross_node_router.py` for cross-node dispatch:
```python
import httpx
_HTTP_CLIENT = httpx.AsyncClient(
    limits=httpx.Limits(
        max_connections=100,           # Total pool size
        max_keepalive_connections=20,  # Persistent connections
        keepalive_expiry=30,           # Seconds before idle close
    ),
    timeout=httpx.Timeout(
        connect=5.0,    # Connection establishment
        read=30.0,      # Response read (_DISPATCH_TIMEOUT_SECONDS)
        write=10.0,     # Request write
        pool=5.0,       # Pool acquisition wait
    ),
)
```

### Concurrent Request Limits (Bulkhead)

The gateway enforces a max of **200 concurrent in-flight requests** via `asyncio.Semaphore`.  
If your deployment handles >200 RPS with p99 latency >1s, increase `_max_concurrent` in `APIGateway.__init__`.

### Worker Formula

```
workers = min(32, cpu_count + 4)   # aiohttp recommendation
```

For CPU-bound OAuth2 validation: scale out horizontally rather than adding workers.

