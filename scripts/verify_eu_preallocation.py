"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Verify Eu Preallocation ≡ Module
# 内涵 ≝ {Verify, Eu, Preallocation}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, VerifyEuPreallocation)}
# 功能 ⊢ {Verify_Eu, Eu_Preallocation, Preallocation_Init}
# =============================================================================

import importlib.util
import sys
from pathlib import Path
from unittest.mock import MagicMock

if __package__ in {None, ""}:
    _bootstrap_path = Path(__file__).with_name("bootstrap.py")
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from .bootstrap import ensure_project_root_on_sys_path


def main():
    ensure_project_root_on_sys_path()
    from nucleus.Z_Microkernel.mesh.synapse.registry import AgentCard, SynapseRegistry
    from nucleus.Z_Spore.interfaces.synapse import ISynapseWorker

    print("🔋 Verifying EU Pre-allocation Gate (US-26 Aligned)...")

    # We use in-memory DB for pure logic check
    registry = SynapseRegistry(db_path=":memory:")

    # 1. Register a "Poor" worker with low EU budget (max_eu_budget < task requirements)
    mock_poor = MagicMock(spec=ISynapseWorker)
    mock_poor.describe.return_value = AgentCard(
        capabilities=["research.longevity"],
        cost_class="low",
        mode="passive",
        max_eu_budget=50.0  # Low metabolic budget
    )
    poor_id = registry.register(mock_poor)
    print(f"   Registered Poor Worker (ID: {poor_id}, Budget: 50 EU)")

    # 2. Register a "Rich" worker with high EU budget
    mock_rich = MagicMock(spec=ISynapseWorker)
    mock_rich.describe.return_value = AgentCard(
        capabilities=["research.longevity"],
        cost_class="high",
        mode="passive",
        max_eu_budget=1000.0  # High metabolic budget
    )
    rich_id = registry.register(mock_rich)
    print(f"   Registered Rich Worker (ID: {rich_id}, Budget: 1000 EU)")

    # 3. Attempt to select for an Expensive Task (Budget: 500 EU)
    # The system should automatically filter out the poor worker.
    print("\n   [Dispatcher] Selecting worker for Expensive Task (Required: 500 EU)...")
    selected = registry.select_for_task(
        task_type="deep_analysis",
        eu_budget=500.0,
        required_capabilities=["research.longevity"]
    )

    if selected and selected.synapse_id == rich_id:
        print(f"   ✅ Success: Correctly selected Rich worker ({selected.synapse_id}).")
        print("      Poor worker was ignored due to EU pre-allocation gate.")
    elif selected and selected.synapse_id == poor_id:
        print("   ❌ Failure: Poor worker selected despite insufficient budget!")
        sys.exit(1)
    else:
        print(f"   ❌ Failure: Unexpected selection result: {selected}")
        sys.exit(1)

    # 4. Attempt to select for a Very Expensive Task (Budget: 2000 EU)
    # Neither worker should be selected.
    print("\n   [Dispatcher] Selecting worker for Ultra Task (Required: 2000 EU)...")
    selected_ultra = registry.select_for_task(
        task_type="global_simulation",
        eu_budget=2000.0,
        required_capabilities=["research.longevity"]
    )

    if selected_ultra is None:
        print("   ✅ Success: Task rejected/No matching workers found.")
        print("      This prevents starvation by ensuring workers are only assigned tasks they can afford.")
    else:
        print(f"   ❌ Failure: Task incorrectly assigned to {selected_ultra.synapse_id} (Violation).")
        sys.exit(1)

    print("\nSuccess: Worker-level EU pre-allocation logic verified.")

if __name__ == "__main__":
    main()
