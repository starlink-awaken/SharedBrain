"""
---
Type: Scenario
Status: ACTIVE
Version: 1.0.0
Summary: Hive Immune Response Demo - Simulating Hard Crash and Collective RCA.
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Scenario F Swarm Rca ≡ Module
# 内涵 ≝ {Scenario, F, Swarm, Rca}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, ScenarioFSwarmRca)}
# 功能 ⊢ {Scenario_F, F_Swarm, Swarm_Init}
# =============================================================================


import asyncio
import os
import sys
from unittest.mock import AsyncMock, MagicMock, patch

# Ensure BOS_ROOT is set
BOS_ROOT = os.getcwd()
sys.path.insert(0, BOS_ROOT)

from organs.D_Immunity.organs.audit_client import EmergencyAuditClient
from organs.D_Immunity.organs.audit_server import EmergencyAuditServer
from organs.D_Immunity.organs.organ_quarantine import OrganQuarantine


async def run_scenario():
    print("🚀 [Scenario F] Starting Hive Immune Response Demo...")

    # 1. Setup Swarm Context
    quarantine_db = "/tmp/demo_quarantine.db"
    if os.path.exists(quarantine_db): os.remove(quarantine_db)

    # Auditor Node (Expert)
    mock_gateway = AsyncMock()
    mock_gateway.generate.return_value = """
SUSPECTED ROOT CAUSE: Memory leak in D-Memory sync buffer.
PATCH:
def sync_buffer(data):
    if len(data) > 1000:
        data.clear()
    return True
"""
    auditor = EmergencyAuditServer(gateway=mock_gateway)

    # Failing Node
    mock_ledger = MagicMock()
    mock_ledger.get_top_experts.return_value = [{"node_id": "Expert-Devil-Node", "score": 99.0, "role": "SecurityAudit"}]
    client = EmergencyAuditClient(ledger=mock_ledger)
    client._quarantine = OrganQuarantine(db_path=quarantine_db)

    print("\n💥 STEP 1: Local Node 'D-Memory' crashes with RuntimeError.")
    try:
        # Simulated failure in code
        raise RuntimeError("Buffer overflow detected in D-Memory sync.")
    except RuntimeError as e:
        code_context = "while True: buffer.append(msg); sync(buffer)"
        ear_payload = client.capture_failure(e, code_context)
        print(f"   [AuditClient] Failure captured: {ear_payload['exception_type']}")

    print("\n📡 STEP 2: Broadcasting Emergency Audit Request (EAR) to Hive Experts.")

    with patch.object(EmergencyAuditClient, "_send_to_expert", new_callable=AsyncMock) as mock_send:
        # Relay to our mock auditor
        async def relay(node_id, payload):
            print(f"   [Transport] Relaying EAR to {node_id}...")
            return await auditor.handle_request(payload)

        mock_send.side_effect = relay
        success_count = await client.broadcast_request(ear_payload)
        print(f"   [AuditClient] EAR broadcast successful. Sent to {success_count} experts.")

    print("\n🧠 STEP 3: Experts performing Root-Cause Analysis (RCA).")
    rca_result = await auditor.handle_request(ear_payload)
    print("   [Auditor] RCA Report generated.")
    print(f"   [Auditor] Report Snippet: {rca_result['rca_report'][:60]}...")

    print("\n💉 STEP 4: Applying Hive Fix via HotLoader (Self-Healing).")
    fix_package = {
        "module_name": "organs.D_Memory.organs.fact_graph",
        "patch_code": rca_result['rca_report'],
        "confidence": 0.95
    }

    # Mocking file system and HotLoader for the demo
    with patch("importlib.util.find_spec") as mock_find, \
         patch("builtins.open", MagicMock()), \
         patch.object(client._hot_loader, "safe_reload", new_callable=AsyncMock) as mock_reload:

        mock_find.return_value = MagicMock(origin="/tmp/demo_fact_graph.py")
        mock_reload.return_value = MagicMock()

        remediated = await client.remediate(fix_package)
        print(f"   [AuditClient] Remediation status: {'✅ REPAIRED' if remediated else '❌ FAILED'}")

    print("\n☣️ STEP 5: Verifying low-confidence scenario (Quarantine).")
    bad_fix = {"module_name": "organs.unreliable", "patch_code": "...", "confidence": 0.4}
    await client.remediate(bad_fix)

    if client._quarantine.is_quarantined("organs.unreliable"):
        print("   [Quarantine] Node 'organs.unreliable' successfully ISOLATED.")

    print("\n✨ [Scenario F] Demo completed successfully. System integrity restored.")
    if os.path.exists(quarantine_db): os.remove(quarantine_db)

if __name__ == "__main__":
    asyncio.run(run_scenario())
