from __future__ import annotations
#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Feedback Loop Demo ≡ Module
# 内涵 ≝ {Feedback, Loop, Demo}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, FeedbackLoopDemo)}
# 功能 ⊢ {Feedback_Loop, Loop_Demo, Demo_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: docs/exec-plans/p10-product-ops-plan.md
Summary: Feedback loop demo — shows task outcome feeding into governance evolution metrics.
---

Demo: Closed Feedback Loop
Shows: Task execution → EU accounting → evolution metrics → committee signal
Requires: Daemon running (python3 -m bin.bos_daemon.main)
Run: python3 docs/archive/legacy_20260428/demos/examples/feedback_loop_demo.py
"""

import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

try:
    import requests
except ImportError:
    print("Install requests: pip install requests")
    sys.exit(1)

_DEMO_REQUEST_ERRORS = (
    AttributeError,
    requests.RequestException,
    TypeError,
    ValueError,
)
_DEMO_IMPORT_ERRORS = (
    AttributeError,
    ImportError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_DEMO_SUMMARY_ERRORS = (
    json.JSONDecodeError,
    OSError,
    TypeError,
    ValueError,
)

DAEMON_URL = "http://localhost:7420"
HEALTH_URL = "http://localhost:8080"
PROJECT_ROOT = Path(__file__).parents[2]
METRICS_DB = PROJECT_ROOT / "data" / "db" / "core"
WEEKLY_SUMMARY = METRICS_DB / "weekly_summary.json"


def _check_daemon() -> bool:
    try:
        r = requests.get(f"{HEALTH_URL}/health", timeout=3)
        return r.json().get("status") == "ok"
    except _DEMO_REQUEST_ERRORS:
        return False


def _read_metrics() -> dict[str, float]:
    """Parse /metrics endpoint into flat dict."""
    try:
        r = requests.get(f"{HEALTH_URL}/metrics", timeout=3)
        out: dict[str, float] = {}
        for line in r.text.splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split()
            if len(parts) >= 2:
                out[parts[0]] = float(parts[-1])
        return out
    except _DEMO_REQUEST_ERRORS:
        return {}


def _system_fingerprint(metrics: dict[str, float]) -> dict:
    """Extract a human-readable system snapshot from metrics."""
    return {
        "eu_balance": metrics.get("bos_eu_balance", 0.0),
        "eu_spent_total": metrics.get("bos_eu_spent_total", 0.0),
        "tasks_total": metrics.get("bos_tasks_total", 0.0),
        "workers_active": metrics.get("bos_workers_active", 0.0),
        "wow_events": metrics.get("bos_wow_event_total", 0.0),
        "uptime": metrics.get("bos_daemon_uptime_seconds", 0.0),
        "ts": datetime.now(UTC).isoformat(),
    }


def _submit_and_wait(intent: str, timeout: float = 30.0) -> dict:
    """Submit a task and wait for completion."""
    try:
        resp = requests.post(
            f"{DAEMON_URL}/api/v1/tasks/",
            json={"intent": intent, "context": {"source": "feedback_loop_demo"}},
            timeout=10,
        )
        resp.raise_for_status()
        task_id = resp.json().get("task_id") or resp.json().get("id")
        if not task_id:
            return {"status": "NO_ID", "raw": resp.json()}

        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                r = requests.get(f"{DAEMON_URL}/api/v1/tasks/{task_id}", timeout=5)
                data = r.json()
                if data.get("status", "").upper() in ("DONE", "COMPLETE", "COMPLETED", "FAILED"):
                    return data
            except _DEMO_REQUEST_ERRORS:
                pass
            time.sleep(0.5)
        return {"status": "TIMEOUT", "task_id": task_id}
    except _DEMO_REQUEST_ERRORS as e:
        return {"status": "ERROR", "error": str(e)}


def _try_evolution_metrics() -> str | None:
    """Attempt to call evolution_metrics.py if available."""
    try:
        evo_path = PROJECT_ROOT / "organs" / "D_Governance" / "organs" / "evolution_metrics.py"
        if not evo_path.exists():
            return None
        import importlib.util
        spec = importlib.util.spec_from_file_location("evolution_metrics", evo_path)
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore[arg-type]
        # Try to get a summary if the module exposes one
        if hasattr(mod, "get_summary"):
            return str(mod.get_summary())
        if hasattr(mod, "EvolutionMetrics"):
            em = mod.EvolutionMetrics()
            if hasattr(em, "summary"):
                return str(em.summary())
        return "(evolution_metrics module loaded — no summary method)"
    except _DEMO_IMPORT_ERRORS as e:
        return f"(evolution_metrics load failed: {e})"


def _update_weekly_summary_hint(before: dict, after: dict, task_result: dict) -> None:
    """Append a hint to weekly_summary.json to signal new data is available."""
    METRICS_DB.mkdir(parents=True, exist_ok=True)
    existing: dict = {}
    if WEEKLY_SUMMARY.exists():
        try:
            existing = json.loads(WEEKLY_SUMMARY.read_text())
        except _DEMO_SUMMARY_ERRORS:
            pass

    now = datetime.now(UTC)
    week_key = f"{now.year}-W{now.isocalendar()[1]:02d}"
    existing.setdefault("week", week_key)
    existing.setdefault("generated_at", now.isoformat())

    # Increment task counts
    tasks_node = existing.setdefault("tasks", {"submitted": 0, "done": 0, "failed": 0})
    tasks_node["submitted"] = tasks_node.get("submitted", 0) + 1
    status_upper = task_result.get("status", "").upper()
    if status_upper in ("DONE", "COMPLETE", "COMPLETED"):
        tasks_node["done"] = tasks_node.get("done", 0) + 1
    elif status_upper == "FAILED":
        tasks_node["failed"] = tasks_node.get("failed", 0) + 1

    # EU delta
    eu_delta = after.get("eu_spent_total", 0) - before.get("eu_spent_total", 0)
    eu_node = existing.setdefault("eu", {"consumed": 0})
    eu_node["consumed"] = eu_node.get("consumed", 0) + max(0, eu_delta)

    # Committee signal
    existing["committee_signal"] = "1 new data point. Run './bos committee evolution-report' for digest."

    WEEKLY_SUMMARY.write_text(json.dumps(existing, indent=2))


def main() -> int:
    print()
    print("🔄 B-OS Closed Feedback Loop Demo")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    if not _check_daemon():
        print("❌ Daemon not running. Start with: python3 -m bin.bos_daemon.main")
        return 1
    print("✅ Daemon online\n")

    # Step 1: System fingerprint BEFORE
    print("1️⃣  System fingerprint (before task):")
    metrics_before = _read_metrics()
    fp_before = _system_fingerprint(metrics_before)
    print(f"   EU Balance:    {fp_before['eu_balance']:.0f}")
    print(f"   EU Spent (Σ):  {fp_before['eu_spent_total']:.0f}")
    print(f"   Tasks (Σ):     {fp_before['tasks_total']:.0f}")
    print(f"   Workers:       {fp_before['workers_active']:.0f} active")
    print(f"   Wow events:    {fp_before['wow_events']:.0f} lifetime")

    # Step 2: Submit task
    print("\n2️⃣  Submitting task...")
    t0 = time.time()
    result = _submit_and_wait("Synthesize a one-sentence summary of the B-OS architecture")
    elapsed = time.time() - t0
    status = result.get("status", "UNKNOWN").upper()
    task_id = result.get("task_id") or result.get("id") or "demo"

    if status in ("DONE", "COMPLETE", "COMPLETED"):
        print(f"   ✅ Task {task_id} completed in {elapsed:.1f}s")
    elif status == "TIMEOUT":
        print("   ⏰ Task timed out (daemon busy) — continuing with metrics demo")
    elif status == "ERROR":
        print(f"   ⚠️  API not available: {result.get('error')} — continuing with metrics demo")
    else:
        print(f"   ℹ️  Status: {status} in {elapsed:.1f}s")

    # Step 3: System fingerprint AFTER
    print("\n3️⃣  System fingerprint (after task):")
    metrics_after = _read_metrics()
    fp_after = _system_fingerprint(metrics_after)
    eu_delta = fp_after["eu_spent_total"] - fp_before["eu_spent_total"]
    wow_delta = fp_after["wow_events"] - fp_before["wow_events"]

    print(f"   EU Balance:    {fp_after['eu_balance']:.0f}  (Δ {fp_after['eu_balance'] - fp_before['eu_balance']:+.0f})")
    print(f"   EU Spent (Σ):  {fp_after['eu_spent_total']:.0f}  (Δ +{max(0, eu_delta):.1f} this task)")
    print(f"   Wow events:    {fp_after['wow_events']:.0f}  (Δ +{int(wow_delta)} this task)")

    # Step 4: Evolution metrics
    print("\n4️⃣  Evolution metrics:")
    evo_summary = _try_evolution_metrics()
    if evo_summary:
        print(f"   {evo_summary}")
    else:
        print("   (evolution_metrics module not callable — model available in D-Governance)")
        print("   Run: ./bos committee evolution-report")

    # Step 5: Update weekly summary
    print("\n5️⃣  Updating weekly summary...")
    try:
        _update_weekly_summary_hint(fp_before, fp_after, result)
        print(f"   ✅ Written to: {WEEKLY_SUMMARY}")
        summary = json.loads(WEEKLY_SUMMARY.read_text())
        print(f"   Week: {summary.get('week')}")
        tasks = summary.get("tasks", {})
        print(f"   Tasks this week: {tasks.get('submitted', 0)} submitted, {tasks.get('done', 0)} done")
        print(f"   Signal: {summary.get('committee_signal', '')}")
    except _DEMO_SUMMARY_ERRORS as e:
        print(f"   ⚠️  Could not write summary: {e}")

    # Summary
    print()
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("✅ Feedback loop closed!")
    print()
    print("   The loop:")
    print("   Task execution → EU accounting → evolution metrics → committee signal")
    print()
    print("   View the full digest:")
    print("   ./bos committee evolution-report")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
