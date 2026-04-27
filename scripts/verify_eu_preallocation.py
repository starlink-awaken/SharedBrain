import sys
import os
import uuid
from pathlib import Path
from unittest.mock import MagicMock

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from nucleus.Z_Microkernel.mesh.synapse.registry import SynapseRegistry, AgentCard, SynapseStatus
from nucleus.interfaces.synapse import ISynapseWorker

def main():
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
        print(f"      Poor worker was ignored due to EU pre-allocation gate.")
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
