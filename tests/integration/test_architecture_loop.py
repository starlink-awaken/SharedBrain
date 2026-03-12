"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================
import os
import sys
from pathlib import Path

# Setup paths like daemon
BOS_ROOT = Path(os.getcwd())
os.environ["BOS_ROOT"] = str(BOS_ROOT)

try:
    # 尝试从 engine 包导入 (如果 organs/D-Execution/organs 在 sys.path)
    from energy_ledger import EnergyLedger
    from engine.synapse_hub import SynapseHub
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent

    # organs/D-Execution/organs/engine
    engine_path = root_path / "organs/D-Execution/organs/engine"
    if str(engine_path) not in sys.path:
        sys.path.insert(0, str(engine_path))

    # organs/D-Economy/organs
    economy_path = root_path / "organs/D-Economy/organs"
    if str(economy_path) not in sys.path:
        sys.path.insert(0, str(economy_path))

    from energy_ledger import EnergyLedger
    from synapse_hub import SynapseHub


def test_loop():
    print("\n--- [B-OS Architectural Deduction Loop] ---")

    # 1. Initialize Economy (Rule-R)
    ledger = EnergyLedger()
    print(f"💰 Initial EU Balance: {ledger.get_balance()} EU")

    # 2. Initialize Synapse Hub
    hub = SynapseHub()
    print(f"🔗 Synapses Loaded: {list(hub.drivers.keys())}")

    # 3. Simulate Worker invoking the sys.shell Synapse
    print(
        "\n🧬 Action: Worker (from YAML) requests to use 'sys.shell' to run 'echo \"Hello B-OS\"'"
    )

    # BaseMembrane cost deduction simulation
    cost = 5  # arbitrary cost
    ledger.deduct_eu("Worker_Test", "sys.shell")
    print(f"📉 BaseMembrane deducted {cost} EU for this operation.")

    # 4. Hub executes it (Zero-Code resolution)
    result = hub.call("sys.shell", "execute", {"command": "echo 'Hello B-OS'"})
    print(f"⚡ Synapse Execution Result: {result}")

    # 5. Final State
    print(f"💰 Final EU Balance: {ledger.get_balance()} EU")
    print("------------------------------------------\n")


if __name__ == "__main__":
    test_loop()
