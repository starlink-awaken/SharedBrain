"""
---
Type: Scenario
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Demo
Summary: 'Scenario B: Swarm Synergy — Gossip, Trust, and Nectar.'
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Scenario B Swarm ≡ Module
# 内涵 ≝ {Scenario, B, Swarm}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, ScenarioBSwarm)}
# 功能 ⊢ {Scenario_B, B_Swarm, Swarm_Init}
# =============================================================================


import asyncio
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nucleus.Z_Core.L0_Genome.gene_package import GenePackage
from organs.D_Economy.organs.energy_ledger import EnergyLedger
from organs.D_Gateway.organs.gene_receiver import GeneReceiver


class TerminalColors:
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

async def run_scenario_b():
    print(f"\n{TerminalColors.BOLD}🌐 Scenario B: Swarm Synergy & Gene Monetization{TerminalColors.END}")
    print(f"{TerminalColors.BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    # 1. Setup Simulation Environment
    print(f"🎬 [1/4] {TerminalColors.OKCYAN}Initializing: Node-B's Immune & Economic layer...{TerminalColors.END}")

    ledger = EnergyLedger(db_path=":memory:")
    ledger.initialize(initial_balance=500.0, force=True)

    receiver = GeneReceiver()
    mock_rep_ledger = MagicMock()
    # Path A: Node-Alpha is a trusted partner (Reputation 0.95)
    mock_rep_ledger.get_score.side_effect = lambda node_id: 0.95 if node_id == "node-alpha" else 0.1
    receiver._ledger = mock_rep_ledger

    print(f"  - Node-B Status: EU Balance = {ledger.get_balance()}")
    print("  - Trusted Peer: node-alpha (Reputation: 0.95)")
    await asyncio.sleep(1)

    # 2. Incoming High-Value Gene from Node-Alpha
    print(f"\n🎬 [2/4] {TerminalColors.OKCYAN}Receiving: Node-Alpha broadcasts 'SwarmOptimizer'...{TerminalColors.END}")

    pkg = GenePackage(
        source_code="class SwarmOptimizer: pass",
        metadata={"name": "SwarmOptimizer", "utility": 0.98}
    )
    data = pkg.serialize()

    print(f"  - Received Package from 'node-alpha' (Size: {len(data)} bytes)")
    await asyncio.sleep(1)

    # 3. Trust-Auto-Load and Payment
    print(f"\n🎬 [3/4] {TerminalColors.OKCYAN}Processing: Verifying trust and performing settlement...{TerminalColors.END}")

    # Patch HotLoader and PathResolver to avoid side effects
    with patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader.safe_reload", return_value=True), \
         patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.get_root", return_value=Path(".")), \
         patch("organs.D_Economy.organs.nectar_payment_bridge.get_ledger", return_value=ledger):

        result = await receiver.handle_incoming_package("node-alpha", data)

    print(f"  - Filter Result: {TerminalColors.OKGREEN}{result}{TerminalColors.END}")
    await asyncio.sleep(1)

    # 4. Final Balance Verification
    print(f"\n🎬 [4/4] {TerminalColors.OKCYAN}Verification: Confirming Nectar transfer...{TerminalColors.END}")

    balances = ledger.get_all_balances()
    print(f"  - Node-B (@System) Final Balance: {TerminalColors.BOLD}{balances.get('@System')}{TerminalColors.END} EU")
    print(f"  - Node-Alpha Final Balance: {TerminalColors.BOLD}{balances.get('node-alpha')}{TerminalColors.END} EU")

    success = (result == "auto_loaded" and balances.get("@System") == 490.0 and balances.get("node-alpha") == 500.0)

    if success:
        print(f"\n✅ {TerminalColors.OKGREEN}Scenario B PASSED: Collaborative evolution with economic accountability is functional.{TerminalColors.END}")
    else:
        print(f"\n❌ {TerminalColors.FAIL}Scenario B FAILED: Balance mismatch or load failure.{TerminalColors.END}")

    return success

if __name__ == "__main__":
    asyncio.run(run_scenario_b())
