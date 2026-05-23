"""Minimal CodexBar quota refresh — sidesteps heavy D_Execution __init__ tree."""
import importlib.util
import logging
import sys
import types as _types

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
log = logging.getLogger("codexbar_cron")

sys.path.insert(0, "/Users/xiamingxing/Workspace/SharedBrain")

# ── Bootstrap: load only quota_router without triggering D_Execution.__init__ ──
MODULE_PATH = "/Users/xiamingxing/Workspace/SharedBrain/organs/D_Execution/organs/llm/quota_router.py"
MODULE_NAME = "organs.D_Execution.organs.llm.quota_router"

# Stub parent packages so import.util.find_spec doesn't cascade into heavy inits
for pkg_name in [
    "organs",
    "organs.D_Execution",
    "organs.D_Execution.organs",
    "organs.D_Execution.organs.llm",
]:
    if pkg_name not in sys.modules:
        sys.modules[pkg_name] = _types.ModuleType(pkg_name)

spec = importlib.util.spec_from_file_location(MODULE_NAME, MODULE_PATH)
if spec is None or spec.loader is None:
    print("FAILED: cannot find quota_router module")
    sys.exit(1)
module = importlib.util.module_from_spec(spec)
sys.modules[MODULE_NAME] = module
spec.loader.exec_module(module)

CodexBarQuotaRouter = module.CodexBarQuotaRouter
_cache = module._cache

# Snapshot before
before_available = set(CodexBarQuotaRouter().get_available_models())
log.info("Before refresh — available: %s", sorted(before_available) if before_available else "(none)")

# Force cache reset → triggers fresh fetch
with _cache._lock:
    _cache._last_fetch = 0.0
    _cache._data = {}

log.info("Cache reset. Fetching fresh quotas...")
quota = _cache.get_quota()

# Snapshot after
after_available = set(CodexBarQuotaRouter().get_available_models())

gained = after_available - before_available
lost = before_available - after_available
total_providers = len(quota)

log.info(
    "Refresh complete: %d providers, %d available",
    total_providers, len(after_available),
)

# Report
lines = []
lines.append("CodexBar quota cache refreshed.")
lines.append(f"  Total providers in cache:  {total_providers}")
lines.append(f"  Available models:          {len(after_available)}")
if after_available:
    lines.append(f"  Available providers:       {', '.join(sorted(after_available))}")
else:
    lines.append("  Available providers:       (none — all quotas exhausted or codexbar unavailable)")
if gained:
    lines.append(f"  🟢 Newly available:        {', '.join(sorted(gained))}")
if lost:
    lines.append(f"  🔴 Newly exhausted:        {', '.join(sorted(lost))}")
if not gained and not lost:
    lines.append("  Status changes:            none (quota state stable)")

print("\n".join(lines))
