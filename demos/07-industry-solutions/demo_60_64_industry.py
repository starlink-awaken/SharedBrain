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
# Demo 60 64 Industry ≡ Module
# 内涵 ≝ {Demo, 60, 64, Industry}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo6064Industry)}
# 功能 ⊢ {Demo_60, 60_64, 64_Init}
# =============================================================================


import importlib
import importlib.util
import os
import tempfile
import time
from pathlib import Path

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
ensure_project_root_on_sys_path()

os.environ.setdefault("BOS_ENV", "test")


def _safe_import(dotted_path: str, attr: str):
    """Import *attr* from *dotted_path* with clear error on failure."""
    mod = importlib.import_module(dotted_path)
    return getattr(mod, attr)


def demo_60_finance():
    """Finance: transaction tracking with EnergyLedger + CapabilityMatcher."""
    print("\n=== 💰 Demo 60: Finance — Energy Ledger + Capability Matcher ===")
    tmp = tempfile.mkdtemp()

    EnergyLedger = _safe_import("organs.D_Economy.organs.energy_ledger", "EnergyLedger")
    ledger = EnergyLedger(db_path=os.path.join(tmp, "economy.db"))
    ledger.initialize(initial_balance=50_000.0)
    print(f"  Initial balance:   {ledger.get_balance():,.1f} EU")

    r1 = ledger.deduct_eu("trader-01", operation="TRADE_EXEC", amount=120.0)
    print(f"  Trade deduction:   {r1['amount']} EU — balance {r1['balance']:,.1f}")

    r2 = ledger.credit_eu(50.0, memo="compliance-rebate")
    print(f"  Credit rebate:     {r2['amount']} EU — balance {r2['balance']:,.1f}")

    RoleManager = _safe_import("organs.D_Memory.organs.role_manager", "RoleManager")
    CapabilityMatcher = _safe_import("organs.D_Execution.organs.role_matcher", "CapabilityMatcher")
    rm = RoleManager(db_path=os.path.join(tmp, "roles.db"))
    matcher = CapabilityMatcher(role_manager=rm)
    print(f"  Matcher valid:     {matcher.validate_internal_state()}")

    ledger.close()


def demo_62_healthcare():
    """Healthcare: patient knowledge graph with FactGraph + HoloMemory."""
    print("\n=== 🏥 Demo 62: Healthcare — FactGraph + HoloMemory ===")
    tmp = tempfile.mkdtemp()

    FactGraph = _safe_import("organs.D_Memory.organs.fact_graph", "FactGraph")
    fg = FactGraph(db_path=os.path.join(tmp, "facts.db"))
    fg.add_fact("patient:001", "diagnosed_with", "type-2-diabetes")
    fg.add_fact("patient:001", "prescribed", "metformin-500mg")
    fg.add_fact("patient:001", "allergy", "penicillin")
    results = fg.query(sub="patient:001")
    print(f"  Patient 001 facts: {len(results)} triples")
    for r in results:
        print(f"    {r['sub']} —[{r['pred']}]→ {r['obj']}")

    HoloMemory = _safe_import("organs.D_Memory.organs.holo_memory", "HoloMemory")
    mem = HoloMemory(db_path=os.path.join(tmp, "memory.db"))
    mem.write("vitals:001", "BP=120/80 HR=72 SpO2=98%", importance=0.9)
    mem.write("lab:001", "HbA1c=6.8% FBG=126mg/dL", importance=0.8)
    vitals = mem.read("vitals:001")
    stats = mem.get_stats()
    print(f"  Vitals recall:     {vitals}")
    print(f"  Memory stats:      WM={stats['wm_size']}, LTM={stats['ltm_size']}")


def demo_63_supply_chain():
    """Supply Chain: service routing with URIRouter + IntentDigestor."""
    print("\n=== 🚚 Demo 63: Supply Chain — URIRouter + IntentDigestor ===")
    tmp = tempfile.mkdtemp()

    URIRouter = _safe_import("nucleus.Z_Microkernel.organs.uri_router", "URIRouter")
    router = URIRouter()
    router.register("logistics", "track", lambda p: {"status": "in_transit", "eta": "2h"})
    router.register("logistics", "inventory", lambda p: {"available": True, "qty": 500})
    routes = router.list_routes()
    print(f"  Registered domains: {list(routes.keys())}")
    if "logistics" in routes:
        print(f"  Logistics routes:   {routes['logistics']}")

    IntentDigestor = _safe_import("organs.D_Execution.organs.intent_digestor", "IntentDigestor")
    digestor = IntentDigestor(db_path=os.path.join(tmp, "tasks.db"))
    particle = digestor.ingest("Optimize warehouse inventory and schedule deliveries")
    subs = digestor.digest(particle, use_llm=False)
    print(f"  Intent ingested:    id={particle.id}")
    print(f"  Sub-tasks created:  {len(subs)}")
    for s in subs:
        print(f"    → {s.intent}")


def main():
    print("=" * 60)
    print("  🏭 SharedBrain B-OS — Industry Solutions (Real Organs)")
    print("=" * 60)

    scenarios = [
        ("Finance", demo_60_finance),
        ("Healthcare", demo_62_healthcare),
        ("Supply Chain", demo_63_supply_chain),
    ]
    for name, fn in scenarios:
        t0 = time.monotonic()
        fn()
        print(f"  ⏱ {name}: {(time.monotonic() - t0) * 1000:.0f}ms\n")

    print("✅ All industry demos completed with real B-OS organs.")


if __name__ == "__main__":
    main()
