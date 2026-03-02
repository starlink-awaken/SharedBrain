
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

# Ensure tests can import microkernel organs and relocated execution engines
# Add project root first, then microkernel organs and domain organs (new locations)
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Execution" / "organs"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Economy" / "organs"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Immunity" / "organs"))

import importlib.util


# Dynamic import of SynapseHub (microkernel) and EnergyLedger (D-Economy)
def _load_module_from(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Could not load module {name} from {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_load_module_from(
    BOS_ROOT / "organs" / "D-Execution" / "organs" / "engine" / "synapse_hub.py",
    "synapse_hub",
)
_load_module_from(
    BOS_ROOT / "organs" / "D-Economy" / "organs" / "energy_ledger.py", "energy_ledger"
)

SynapseHub = sys.modules["synapse_hub"].SynapseHub
EnergyLedger = sys.modules["energy_ledger"].EnergyLedger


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
