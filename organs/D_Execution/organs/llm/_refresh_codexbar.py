"""Force-refresh the CodexBar quota cache and report status changes.

Invoked by hourly cron job.  Idempotent — safe to run multiple times.
"""
import importlib
import logging
import sys

# Enable logging so we capture what the module logs
logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
log = logging.getLogger("codexbar_refresh")

# ── 1. Import the quota-router module (force-reload to clear any stale singletons) ──
sys.path.insert(0, "/Users/xiamingxing/Workspace/SharedBrain")
module = importlib.import_module("organs.D_Execution.organs.llm.quota_router")
importlib.reload(module)

CodexBarQuotaRouter = module.CodexBarQuotaRouter
_cache = module._cache  # module-level singleton

# ── 2. Snapshot "before" state ──
before_available = set(CodexBarQuotaRouter().get_available_models())
log.info("Before refresh — available models: %s", sorted(before_available) if before_available else "(none)")

# ── 3. Force a fresh fetch by resetting the last-fetch timestamp ──
with _cache._lock:
    _cache._last_fetch = 0.0
    _cache._data = {}

log.info("Cache reset. Triggering fresh CodexBar fetch ...")

# Call get_quota() — this will see the stale TTL and re-fetch
quota = _cache.get_quota()

# ── 4. Snapshot "after" state ──
after_available = set(CodexBarQuotaRouter().get_available_models())

# ── 5. Compute deltas ──
gained = after_available - before_available
lost = before_available - after_available
total_providers = len(quota)

log.info(
    "Refresh complete: %d providers in cache, %d available (%s)",
    total_providers,
    len(after_available),
    sorted(after_available) if after_available else "(none)",
)

# ── 6. Report ──
lines = []
lines.append(f"CodexBar quota cache refreshed.")
lines.append(f"  Total providers in cache:  {total_providers}")
lines.append(f"  Available models:          {len(after_available)}")
if after_available:
    lines.append(f"  Available providers:       {', '.join(sorted(after_available))}")
else:
    lines.append(f"  Available providers:       (none — all quotas exhausted or codexbar unavailable)")
if gained:
    lines.append(f"  🟢 Newly available:        {', '.join(sorted(gained))}")
if lost:
    lines.append(f"  🔴 Newly exhausted:        {', '.join(sorted(lost))}")
if not gained and not lost:
    lines.append(f"  Status changes:            none (quota state stable)")

print("\n".join(lines))
