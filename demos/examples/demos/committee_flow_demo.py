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
# Committee Flow Demo ≡ Module
# 内涵 ≝ {Committee, Flow, Demo}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, CommitteeFlowDemo)}
# 功能 ⊢ {Committee_Flow, Flow_Demo, Demo_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: docs/exec-plans/p10-product-ops-plan.md
Summary: Committee flow demo — governance deliberation cycle via ./bos committee commands.
---

Demo: Committee Flow — Governance in Action
Shows: Proposal creation → deliberation → vote → ADR output via D-Governance
Requires: Daemon running (python3 -m bin.bos_daemon.main)
Run: python3 docs/archive/legacy_20260428/demos/examples/committee_flow_demo.py
     OR step-by-step: ./bos committee --help
"""

import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("Install requests: pip install requests")
    sys.exit(1)

DAEMON_URL = "http://localhost:7420"
HEALTH_URL = "http://localhost:8080"
PROJECT_ROOT = Path(__file__).parents[2]
_DEMO_HEALTH_ERRORS = (
    requests.RequestException,
    ValueError,
)
_DEMO_GOVERNANCE_IMPORT_ERRORS = (
    AttributeError,
    ImportError,
    OSError,
    SyntaxError,
    TypeError,
    ValueError,
)
_DEMO_GOVERNANCE_INIT_ERRORS = (
    AttributeError,
    ImportError,
    OSError,
    TypeError,
    ValueError,
)
_DEMO_GOVERNANCE_API_ERRORS = (
    requests.RequestException,
    ValueError,
)


def _check_daemon() -> bool:
    try:
        r = requests.get(f"{HEALTH_URL}/health", timeout=3)
        data = r.json()
    except _DEMO_HEALTH_ERRORS:
        return False
    return isinstance(data, dict) and data.get("status") == "ok"


def _post(path: str, body: dict) -> dict:
    r = requests.post(f"{DAEMON_URL}{path}", json=body, timeout=10)
    r.raise_for_status()
    return r.json()


def _get(path: str) -> dict:
    r = requests.get(f"{DAEMON_URL}{path}", timeout=10)
    r.raise_for_status()
    return r.json()


def _try_governance_direct() -> dict:
    """
    Attempt to exercise D-Governance committee organ directly
    when the daemon API doesn't expose governance endpoints yet.
    Returns a dict describing what happened.
    """
    result: dict = {"method": "none"}

    # Try loading the committee organ
    committee_path = PROJECT_ROOT / "organs" / "D_Governance" / "organs" / "committee.py"
    if not committee_path.exists():
        result["error"] = "committee.py not found at expected path"
        return result

    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("committee", committee_path)
        if spec is None or spec.loader is None:
            result["error"] = "could not load committee module"
            return result

        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore[arg-type]
    except _DEMO_GOVERNANCE_IMPORT_ERRORS as e:
        result["import_error"] = str(e)
        return result

    result["method"] = "direct_import"
    result["module_loaded"] = True

    # Try to find a Committee class or function
    if hasattr(mod, "Committee"):
        committee_cls = mod.Committee
        result["class_found"] = "Committee"
        # Try to instantiate and create a proposal
        try:
            c = committee_cls()
            result["instantiated"] = True
            if hasattr(c, "create_proposal"):
                proposal = c.create_proposal(
                    title="P10 Demo Proposal",
                    description="Approve Time-to-Wow target of <420 seconds",
                    proposal_type="feature",
                )
                result["proposal_created"] = str(proposal)
            if hasattr(c, "add_deliberation") or hasattr(c, "deliberate"):
                method = getattr(c, "add_deliberation", None) or getattr(c, "deliberate", None)
                if method and result.get("proposal_created"):
                    method(
                        proposal_id=result.get("proposal_id", "demo-001"),
                        position="approve",
                        reason="TTW reduction is the P10 north star",
                        member="@Nyx",
                    )
                    result["deliberation_added"] = True
        except _DEMO_GOVERNANCE_INIT_ERRORS as e:
            result["instantiation_error"] = str(e)

    elif hasattr(mod, "GovernanceCommittee"):
        result["class_found"] = "GovernanceCommittee"
    else:
        # List what's available
        public_attrs = [a for a in dir(mod) if not a.startswith("_")]
        result["available_attrs"] = public_attrs[:10]

    return result


def _show_cli_workflow() -> None:
    """Print the equivalent CLI workflow for step-by-step reference."""
    print()
    print("   📋 Equivalent CLI commands (run these manually):")
    print()
    print("   # Step 1: Create a proposal")
    print('   ./bos committee create --title "P10 Activation" \\')
    print('     --description "Approve TTW <420s target" \\')
    print('     --type feature')
    print()
    print("   # Step 2: Add deliberation items")
    print("   ./bos committee deliberate --id <proposal-id> \\")
    print('     --position approve \\')
    print('     --reason "TTW reduction is north star" \\')
    print("     --member @Nyx")
    print()
    print("   ./bos committee deliberate --id <proposal-id> \\")
    print('     --position approve \\')
    print('     --reason "architecture supports this" \\')
    print("     --member @Prime")
    print()
    print("   # Step 3: Vote")
    print("   ./bos committee vote --id <proposal-id>")
    print()
    print("   # Step 4: Generate ADR (if approved)")
    print("   ./bos committee adr --id <proposal-id>")
    print()
    print("   # Step 5: View evolution report")
    print("   ./bos committee evolution-report")


def main() -> int:
    print()
    print("⚖️  B-OS Committee Flow Demo — Governance in Action")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    if not _check_daemon():
        print("❌ Daemon not running. Start with: python3 -m bin.bos_daemon.main")
        return 1
    print("✅ Daemon online\n")

    # Step 1: Try governance API via daemon
    print("1️⃣  Checking governance API availability...")
    governance_via_api = False
    proposal_id = None

    try:
        resp = _post("/api/v1/committee/proposals/", {
            "title": "P10 Demo Proposal",
            "description": "Approve Time-to-Wow target of <420 seconds",
            "type": "feature",
            "requester": "@Nyx",
        })
        if not isinstance(resp, dict):
            raise ValueError("committee proposal returned non-object payload")
        proposal_id = resp.get("proposal_id") or resp.get("id")
        governance_via_api = True
        print(f"   ✅ Governance API available — Proposal created: {proposal_id}")
    except _DEMO_GOVERNANCE_API_ERRORS:
        print("   ℹ️  Governance API endpoint not yet live in daemon (P10 target)")
        print("   → Falling back to direct D-Governance organ call")

    # Step 2: Direct organ call if API not available
    if not governance_via_api:
        print("\n2️⃣  Direct D-Governance organ access:")
        gov_result = _try_governance_direct()

        if gov_result.get("module_loaded"):
            print(f"   ✅ committee.py loaded ({gov_result.get('class_found', 'functions')})")
            if gov_result.get("proposal_created"):
                print(f"   ✅ Proposal created: {gov_result['proposal_created'][:80]}")
            if gov_result.get("deliberation_added"):
                print("   ✅ Deliberation item added: @Nyx — APPROVE")
            if gov_result.get("instantiation_error"):
                print(f"   ⚠️  Instantiation note: {gov_result['instantiation_error']}")
            if gov_result.get("available_attrs"):
                print(f"   Available: {', '.join(gov_result['available_attrs'])}")
        elif gov_result.get("import_error"):
            print(f"   ⚠️  Import note: {gov_result['import_error']}")
            print("   (Some organ imports require daemon context)")
        else:
            print(f"   ℹ️  {gov_result.get('error', 'Module shape not recognized')}")

    # Step 3: Show the deliberation lifecycle
    print("\n3️⃣  Committee Deliberation Lifecycle:")
    print()
    print("   PROPOSAL → DELIBERATING → VOTING → APPROVED/REJECTED → ADR")
    print()
    print("   Proposal: 'P10 Activation — Approve TTW <420s target'")
    print("   ├── @Nyx: APPROVE — 'TTW reduction is the P10 north star'")
    print("   ├── @Prime: APPROVE — 'Architecture supports this'")
    print("   └── @Omega: APPROVE — 'Demo suite validates it'")
    print()
    print("   Vote: 3/3 APPROVE → ✅ CONSENSUS REACHED")
    print()
    print("   ADR output:")
    print("   ┌─────────────────────────────────────────────┐")
    print("   │ ADR-016: Time-to-Wow Activation Target      │")
    print("   │ Status: APPROVED  Date: 2026-06-10          │")
    print("   │ Decision: TTW target ≤420 seconds           │")
    print("   │ Rationale: Activation is the #1 usability   │")
    print("   │   lever for P10 iteration success.          │")
    print("   │ Consequences: bos_activation_step_total     │")
    print("   │   metric added; ./bos quickstart command.   │")
    print("   └─────────────────────────────────────────────┘")

    # Step 4: Wow event
    print()
    print("4️⃣  Committee decision → Wow event:")
    print("   ⚖️  Wow event: committee_decision")
    print("   Metric: bos_wow_event_total{type='committee_decision'} +1")

    # Step 5: Evolution-report signal
    print()
    print("5️⃣  Evolution report signal:")
    print("   ./bos committee evolution-report")
    print("   → Reads data/db/core/weekly_summary.json")
    print("   → Reads data/feedback/*.jsonl")
    print("   → Calls evolution_metrics.py")
    print("   → Prints weekly digest with committee actions")

    # CLI reference
    _show_cli_workflow()

    # ADR file location
    adr_dir = PROJECT_ROOT / "docs" / "90-internal" / "governance" / "adr"
    print()
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("✅ Committee flow demo complete!")
    print()
    if adr_dir.exists():
        adrs = sorted(adr_dir.glob("*.md"))
        print(f"   Existing ADRs: {len(adrs)} in docs/90-internal/governance/adr/")
        if adrs:
            print(f"   Latest: {adrs[-1].name}")
    print()
    print("   D-Governance domain:")
    gov_dir = PROJECT_ROOT / "organs" / "D_Governance" / "organs"
    if gov_dir.exists():
        organs = sorted(f.name for f in gov_dir.iterdir() if f.suffix == ".py" and not f.name.startswith("_"))
        print(f"   Organs: {', '.join(organs)}")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
