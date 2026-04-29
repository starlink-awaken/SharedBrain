#!/usr/bin/env bash
# =============================================================================
# SharedBrain B-OS — Docker Smoke Test
# =============================================================================
# Builds the image, starts the container, verifies health, then cleans up.
# Exit code 0 = PASS, non-zero = FAIL.
# =============================================================================
set -euo pipefail

readonly IMAGE_NAME="sharedbrain-bos:smoke-test"
readonly CONTAINER_NAME="bos-smoke-test-$$"
readonly HEALTH_PORT=8080
readonly API_PORT=7420
readonly MCP_PORT=7421
readonly MAX_WAIT=60          # seconds to wait for health
readonly POLL_INTERVAL=2      # seconds between health polls

cleanup() {
    echo "🧹  Cleaning up..."
    docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true
    docker rmi "$IMAGE_NAME" >/dev/null 2>&1 || true
}
trap cleanup EXIT

# ── Step 1: Build ─────────────────────────────────────────────────────────────
echo "🔨  Building image ($IMAGE_NAME) from docs/deployment/Dockerfile..."
docker build \
    -t "$IMAGE_NAME" \
    -f docs/deployment/Dockerfile \
    . \
    --quiet

echo "✅  Image built successfully."

# ── Step 2: Start container ───────────────────────────────────────────────────
echo "🚀  Starting container ($CONTAINER_NAME)..."
docker run -d \
    --name "$CONTAINER_NAME" \
    -p "${HEALTH_PORT}:${HEALTH_PORT}" \
    -p "${API_PORT}:${API_PORT}" \
    -p "${MCP_PORT}:${MCP_PORT}" \
    -e BOS_API_PORT="${API_PORT}" \
    -e BOS_MCP_PORT="${MCP_PORT}" \
    -e BOS_HEALTH_PORT="${HEALTH_PORT}" \
    "$IMAGE_NAME"

echo "✅  Container started."

# ── Step 3: Wait for health ──────────────────────────────────────────────────
echo "⏳  Waiting for health endpoint (max ${MAX_WAIT}s)..."
elapsed=0
healthy=false

while [ "$elapsed" -lt "$MAX_WAIT" ]; do
    if curl -sf "http://localhost:${HEALTH_PORT}/health" >/dev/null 2>&1; then
        healthy=true
        break
    fi
    sleep "$POLL_INTERVAL"
    elapsed=$((elapsed + POLL_INTERVAL))
    printf "   %ds...\r" "$elapsed"
done
echo ""

if [ "$healthy" = true ]; then
    echo "✅  Health endpoint responded after ${elapsed}s."
else
    echo "❌  FAIL: Health endpoint did not respond within ${MAX_WAIT}s."
    echo "    Container logs:"
    docker logs --tail 30 "$CONTAINER_NAME"
    exit 1
fi

# ── Step 4: Verify health response ──────────────────────────────────────────
echo "🔍  Verifying /health response..."
health_response=$(curl -sf "http://localhost:${HEALTH_PORT}/health")
echo "    Response: $health_response"

if echo "$health_response" | grep -q '"status"'; then
    echo "✅  /health response contains 'status' field."
else
    echo "❌  FAIL: /health response missing 'status' field."
    exit 1
fi

# ── Step 5: Verify /health/simple ────────────────────────────────────────────
echo "🔍  Verifying /health/simple..."
simple_response=$(curl -sf "http://localhost:${HEALTH_PORT}/health/simple" || true)
if [ -n "$simple_response" ]; then
    echo "    Response: $simple_response"
    echo "✅  /health/simple responded."
else
    echo "⚠️   /health/simple not available (non-critical)."
fi

# ── Step 6: Check ports ─────────────────────────────────────────────────────
echo "🔍  Verifying API port ${API_PORT}..."
if curl -sf "http://localhost:${API_PORT}/health" >/dev/null 2>&1; then
    echo "✅  API port ${API_PORT} is responsive."
else
    echo "⚠️   API port ${API_PORT} not responding (may use different base path)."
fi

# ── Result ───────────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════"
echo "  🎉  SMOKE TEST PASSED"
echo "═══════════════════════════════════════════"
exit 0
