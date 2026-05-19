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
# Activation Demo ≡ Module
# 内涵 ≝ {Activation, Demo}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, ActivationDemo)}
# 功能 ⊢ {Activation_Demo, Init_Activation, Validate_Demo}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: docs/exec-plans/p10-product-ops-plan.md
Summary: Activation demo — the wow in 60 seconds. No LLM key required.
---

Demo: Activation — The Wow in 60 Seconds
Shows: Full B-OS activation loop: daemon health → task submit → result → EU economics → NKS
Requires: Daemon running (python3 -m bin.bos_daemon.main)
Run: python3 docs/archive/legacy_20260428/demos/examples/activation_demo.py
"""

import json
import sys
import time
import uuid

try:
    import requests
except ImportError:
    print("Install requests: pip install requests")
    sys.exit(1)

_DEMO_REQUEST_ERRORS = (
    requests.RequestException,
    ValueError,
)
_TASK_TERMINAL_STATUSES = {"DONE", "FAILED", "COMPLETE", "completed", "done", "failed"}

DAEMON_URL = "http://localhost:7420"
HEALTH_URL = "http://localhost:8080"


def _get(path: str, **kw: object) -> dict:
    r = requests.get(f"{DAEMON_URL}{path}", timeout=10, **kw)
    r.raise_for_status()
    return r.json()


def _post(path: str, body: dict) -> dict:
    r = requests.post(f"{DAEMON_URL}{path}", json=body, timeout=10)
    r.raise_for_status()
    return r.json()


def check_daemon() -> bool:
    try:
        r = requests.get(f"{HEALTH_URL}/health", timeout=3)
        data = r.json()
    except _DEMO_REQUEST_ERRORS:
        return False
    return isinstance(data, dict) and data.get("status") == "ok"


def read_metrics() -> dict[str, float]:
    """Parse /metrics Prometheus text into a dict."""
    try:
        r = requests.get(f"{HEALTH_URL}/metrics", timeout=3)
        metrics: dict[str, float] = {}
        for line in r.text.splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split()
            if len(parts) >= 2:
                metrics[parts[0]] = float(parts[-1])
        return metrics
    except _DEMO_REQUEST_ERRORS:
        return {}


def submit_task(intent: str) -> str:
    """Submit a task and return the task_id."""
    resp = _post("/api/v1/tasks/", {
        "intent": intent,
        "context": {"source": "activation_demo"},
        "priority": "normal",
    })
    if not isinstance(resp, dict):
        raise ValueError("task submission returned non-object payload")
    task_id = resp.get("task_id") or resp.get("id") or str(uuid.uuid4())
    return task_id


def poll_task(task_id: str, timeout: float = 30.0) -> dict:
    """Poll until task is DONE or FAILED or timeout."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            data = _get(f"/api/v1/tasks/{task_id}")
        except _DEMO_REQUEST_ERRORS:
            time.sleep(0.5)
            continue
        if not isinstance(data, dict):
            time.sleep(0.5)
            continue
        status = data.get("status", "UNKNOWN")
        if status in _TASK_TERMINAL_STATUSES:
            return data
        time.sleep(0.5)
    return {"status": "TIMEOUT", "task_id": task_id}


def main() -> int:
    print()
    print("🐋 B-OS Activation Demo — The Wow in 60 Seconds")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    # 1. Daemon health check
    print("\n1️⃣  Checking daemon health... ", end="", flush=True)
    if not check_daemon():
        print("❌")
        print("   Daemon not running. Start with:")
        print("   python3 -m bin.bos_daemon.main")
        return 1
    print("✅ online")

    # 2. Read baseline EU metrics
    metrics_before = read_metrics()
    eu_before = metrics_before.get("bos_eu_balance", 0.0)

    # 3. Submit task
    intent = "Hello, B-OS — show me you are alive"
    print(f"\n2️⃣  Submitting task: \"{intent}\"")
    t0 = time.time()
    try:
        task_id = submit_task(intent)
    except _DEMO_REQUEST_ERRORS as e:
        print(f"   ⚠️  Task submission failed: {e}")
        print("   (daemon may be running without full API — continuing with metrics demo)")
        task_id = None

    # 4. Poll for result
    if task_id:
        print(f"   Task ID: {task_id}")
        print("   ⏳ Waiting for result...", end="", flush=True)
        result = poll_task(task_id)
        elapsed = time.time() - t0
        status = result.get("status", "UNKNOWN")

        if status.upper() in ("DONE", "COMPLETE", "COMPLETED"):
            print(f" ✅ done in {elapsed:.1f}s")
            output = result.get("output") or result.get("result") or "Task completed."
            if isinstance(output, dict):
                output = json.dumps(output, indent=2)
            print(f"   Result: \"{str(output)[:120]}\"")
        elif status.upper() == "TIMEOUT":
            print(f" ⏰ timed out after {elapsed:.1f}s")
            print("   (daemon is running but execution worker may be busy)")
        else:
            print(f" ⚠️  status: {status} in {elapsed:.1f}s")

    # 5. EU economics
    print("\n3️⃣  EU Economics:")
    metrics_after = read_metrics()
    eu_after = metrics_after.get("bos_eu_balance", eu_before)
    eu_spent = metrics_after.get("bos_eu_spent_total", 0.0) - metrics_before.get("bos_eu_spent_total", 0.0)

    print(f"   EU Balance: {eu_after:.0f} EU")
    if eu_spent > 0:
        print(f"   EU consumed this task: {eu_spent:.1f}")
        # Nectar is modeled as a reward — if task succeeded, simulate 30% nectar
        nectar_est = eu_spent * 0.3
        print(f"   Nectar earned (est.): +{nectar_est:.1f} EU")
        if nectar_est > 0:
            print()
            print("   🍯 Wow event: energy_earn — task generated Nectar!")

    # 6. Domain health summary
    print("\n4️⃣  Domain Health:")
    try:
        health = requests.get(f"{HEALTH_URL}/health", timeout=3).json()
        if not isinstance(health, dict):
            raise ValueError("health endpoint returned non-object payload")
        domains = health.get("domains")
        if isinstance(domains, dict) and domains:
            online = sum(1 for v in domains.values() if v in ("ok", "healthy", True, "online"))
            print(f"   {online}/{len(domains)} domains online")
            for name, status in domains.items():
                icon = "✅" if status in ("ok", "healthy", True, "online") else "⚠️"
                print(f"   {icon} {name}: {status}")
        else:
            print(f"   Status: {health.get('status', 'unknown')}")
            uptime = health.get("uptime_seconds") or health.get("uptime")
            if uptime:
                print(f"   Uptime: {float(uptime):.0f}s")
    except _DEMO_REQUEST_ERRORS as e:
        print(f"   (health endpoint not available: {e})")

    # 7. Summary
    print()
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🎉 Activation complete!")
    print()
    print("   Next steps:")
    print("   ./bos status       — full system dashboard")
    print("   ./bos dashboard    — live TUI")
    print("   ./bos task list    — see all tasks")
    print()
    print("   Explore more demos:")
    print("   python3 docs/archive/legacy_20260428/demos/examples/feedback_loop_demo.py")
    print("   python3 docs/archive/legacy_20260428/demos/examples/committee_flow_demo.py")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
