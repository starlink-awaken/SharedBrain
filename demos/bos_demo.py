#!/usr/bin/env python3
"""B-OS Full Stack Demo — showcases M1-M12 capabilities.

Usage:
    python3 demos/bos_demo.py
    python3 demos/bos_demo.py --section plugins
    python3 demos/bos_demo.py --section federation
    python3 demos/bos_demo.py --section rl
    python3 demos/bos_demo.py --section tenant
    python3 demos/bos_demo.py --section rbac
    python3 demos/bos_demo.py --section doctor
    python3 demos/bos_demo.py --section trace
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Add config/ to sys.path so plugins.examples.* can still be imported
_config_path = str(REPO_ROOT / "config")
if _config_path not in sys.path:
    sys.path.insert(0, _config_path)

# Add domain 'organs' subfolders to sys.path for internal domain imports
for domain in [
    "D-Economy",
    "D-Execution",
    "D-Genesis",
    "D-Immunity",
    "D-Memory",
    "D-Excretion",
    "D-Gateway",
]:
    _domain_organs_path = str(REPO_ROOT / "organs" / domain / "organs")
    if _domain_organs_path not in sys.path:
        sys.path.insert(0, _domain_organs_path)

# Add underscored alias for nucleus imports
_nucleus_path = str(REPO_ROOT / "nucleus")
if _nucleus_path not in sys.path:
    sys.path.insert(0, _nucleus_path)


def demo_plugin_system() -> None:
    """Demonstrate Plugin System (M5+M11): calculator and file-reader plugins."""
    print("\n=== DEMO: Plugin System (M5+M11) ===")
    from plugins.examples.calculator import CalculatorPlugin
    from plugins.examples.file_reader import FileReaderPlugin

    # --- Calculator plugin (async interface) ---
    async def _run_calculator() -> dict:
        calc = CalculatorPlugin()
        await calc.init({})
        return await calc.execute({"action": "eval", "expression": "2 ** 10 + 42"})

    result = asyncio.run(_run_calculator())
    if not result.get("success"):
        raise RuntimeError(f"Calculator plugin failed: {result.get('error')}")
    print(f"  Calculator: 2**10 + 42 = {result['result']}")

    # --- File reader plugin (sync interface) ---
    reader = FileReaderPlugin()
    reader.initialize({"base_path": str(REPO_ROOT)})
    fr_result = reader.execute("search_files", {"query": "plugin", "directory": "config/plugins"})
    if not fr_result.get("success"):
        raise RuntimeError(f"FileReader plugin failed: {fr_result}")
    print(f"  FileReader: found {fr_result['count']} files matching 'plugin'")

    print("  ✅ Plugin system OK")


def demo_federation() -> None:
    """Demonstrate Federation (M4+M6): node identity and key material."""
    print("\n=== DEMO: Federation (M4+M6) ===")
    from organs.D_Gateway.organs.node_identity import NodeIdentityManager

    nim = NodeIdentityManager()
    identity = nim.load_or_create()
    print(f"  Local node ID: {identity.node_id[:16]}...")
    print(f"  Node display name: {identity.display_name}")
    print(f"  Node public key (b64 prefix): {identity.public_key[:16]}...")
    print("  ✅ Node identity OK")


def demo_rl_router() -> None:
    """Demonstrate RL Autonomous Router (M10): Q-learning agent training."""
    print("\n=== DEMO: RL Autonomous Router (M10) ===")
    from organs.D_Execution.organs.rl_optimizer import QLearningAgent

    # Train a simple agent — reward node_a consistently
    agent = QLearningAgent(actions=["node_a", "node_b", "local"])
    for _ in range(50):
        action = agent.choose_action(("search", 0, 0))
        reward = 1.0 if action == "node_a" else -0.5
        agent.learn(("search", 0, 0), action, reward, ("search", 0, 0))

    best = agent.get_best_action(("search", 0, 0))
    stats = agent.stats()
    print(f"  After 50 episodes: best action = {best!r}")
    print(f"  Epsilon (exploration): {stats['epsilon']:.4f}")
    print(f"  States discovered: {stats['num_states']}")
    print("  ✅ RL Router OK")


def demo_tenant_quota() -> None:
    """Demonstrate Multi-Tenant EU Quotas (M9): create tenant, deduct, enforce limit."""
    print("\n=== DEMO: Multi-Tenant EU Quotas (M9) ===")
    from nucleus.interfaces.tenant import QuotaExceededError, TenantManager

    mgr = TenantManager()
    t = mgr.create_tenant("demo-corp", "Demo Corp", eu_quota=100.0)
    mgr.deduct_eu("demo-corp", 30.0)
    mgr.deduct_eu("demo-corp", 20.0)

    # Refresh tenant object from manager
    t = mgr.get_tenant("demo-corp")
    print(f"  Tenant: {t.name}")
    print(f"  EU quota: {t.eu_quota}")
    print(f"  EU used: {t.eu_used}")
    print(f"  EU available: {t.eu_available()}")
    print(f"  Utilization: {t.utilization_pct()}%")

    try:
        mgr.deduct_eu("demo-corp", 999.0)
        raise AssertionError("Expected QuotaExceededError was not raised")
    except QuotaExceededError as e:
        print(f"  ✅ Quota enforcement: {e}")


def demo_rbac() -> None:
    """Demonstrate RBAC (M12): register principals, check and enforce permissions."""
    print("\n=== DEMO: RBAC (M12) ===")
    from nucleus.interfaces.rbac import AccessDeniedError, Permission, RBACManager

    mgr = RBACManager()
    mgr.register_principal("alice", "demo-corp", roles=["admin"])
    mgr.register_principal("bob", "demo-corp", roles=["viewer"])

    alice_can = mgr.check_permission("alice", Permission.EU_DEDUCT)
    bob_can = mgr.check_permission("bob", Permission.EU_DEDUCT)
    print(f"  Alice (admin) can deduct EU: {alice_can}")
    print(f"  Bob (viewer) can deduct EU: {bob_can}")

    try:
        mgr.require_permission("bob", Permission.EU_DEDUCT)
        raise AssertionError("Expected AccessDeniedError was not raised")
    except AccessDeniedError as e:
        print(f"  ✅ RBAC enforcement: {e}")


def demo_doctor() -> None:
    """Demonstrate System Doctor (M12): run all health checks and report status."""
    print("\n=== DEMO: System Doctor (M12) ===")
    from nucleus.interfaces.diagnostics import get_system_doctor

    doctor = get_system_doctor()
    report = doctor.run()
    print(f"  Checks run: {len(report.results)}")
    print(f"  Passed: {report.passed}")
    print(f"  Warned: {report.warned}")
    print(f"  Failed: {report.failed}")
    print(f"  Overall: {report.overall_status.value.upper()}")
    print("  ✅ Doctor OK")


def demo_trace() -> None:
    """Demonstrate Distributed Trace Context (M8): start trace and propagate IDs."""
    print("\n=== DEMO: Distributed Trace Context (M8) ===")
    from nucleus.interfaces.trace_context import TraceContext, start_trace  # noqa: F401

    ctx = start_trace("demo-root")
    print(f"  Trace ID: {ctx.trace_id}")
    print(f"  Root span: {ctx.root_span}")
    print(f"  Header: {ctx.to_header()}")
    print("  ✅ Trace context OK")


# ---------------------------------------------------------------------------
# Section registry
# ---------------------------------------------------------------------------

SECTIONS: dict[str, object] = {
    "plugins": demo_plugin_system,
    "federation": demo_federation,
    "rl": demo_rl_router,
    "tenant": demo_tenant_quota,
    "rbac": demo_rbac,
    "doctor": demo_doctor,
    "trace": demo_trace,
}


def main() -> None:
    """Entry point: parse args, run requested demo sections."""
    parser = argparse.ArgumentParser(description="B-OS Full Stack Demo")
    parser.add_argument(
        "--section",
        choices=list(SECTIONS),
        default=None,
        help="Run only this section (default: all)",
    )
    args = parser.parse_args()

    print("🧠 SharedBrain B-OS — Full Stack Demo")
    print("=" * 50)

    import importlib as _importlib  # noqa: F401 — trigger module presence check

    sections = [SECTIONS[args.section]] if args.section else list(SECTIONS.values())
    errors: list[str] = []

    for fn in sections:
        try:
            fn()  # type: ignore[operator]
        except Exception as exc:  # noqa: BLE001 — calls user-provided demo section functions; cannot predict exception types
            print(f"  ❌ ERROR in {fn.__name__}: {exc}")  # type: ignore[union-attr]
            errors.append(str(exc))

    print("\n" + "=" * 50)
    if errors:
        print(f"❌ Demo completed with {len(errors)} error(s)")
        sys.exit(1)
    else:
        print("✅ All demo sections passed!")


if __name__ == "__main__":
    main()
