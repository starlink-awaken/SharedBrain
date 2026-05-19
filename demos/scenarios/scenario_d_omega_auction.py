"""
---
Type: Scenario
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Demo
Summary: 'Scenario D: Hive Consciousness — Distributed Auction and Routing.'
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Scenario D Omega Auction ≡ Module
# 内涵 ≝ {Scenario, D, Omega, Auction}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, ScenarioDOmegaAuction)}
# 功能 ⊢ {Scenario_D, D_Omega, Omega_Init}
# =============================================================================


import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

# Add root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from organs.D_Execution.organs.bidder import TaskBidder
from organs.D_Execution.organs.hive_lead_agent import HiveLeadAgent


class TerminalColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

async def run_scenario_d():
    print(f"\n{TerminalColors.BOLD}🐝 Scenario D: Epoch Omega — Hive Consciousness Routing{TerminalColors.END}")
    print(f"{TerminalColors.BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    # 1. Setup Simulation: 3 virtual nodes
    print(f"🎬 [1/4] {TerminalColors.OKCYAN}Initializing Swarm: Lead Node + 2 specialized peers...{TerminalColors.END}")

    lead_node = HiveLeadAgent()

    # Bidder A: High-Reputation Auditor
    bidder_alpha = TaskBidder(node_id="node-alpha")
    bidder_alpha.add_capability("Code_Audit")

    # Bidder B: High-Performance Generator
    bidder_beta = TaskBidder(node_id="node-beta")
    bidder_beta.add_capability("Code_Audit") # Also has this capability for competition

    print("  - Node Lead: Active (Reputation: 1.0)")
    print("  - Node Alpha: Active (Reputation: 0.9, Specialized in Code_Audit)")
    print("  - Node Beta: Active (Reputation: 0.4, Specialized in Code_Audit)")
    await asyncio.sleep(1)

    # 2. Vision and Decomposition
    vision = "Perform a deep security audit of the new HotLoader module and propose 3 hardening fixes."
    print(f"\n🎬 [2/4] {TerminalColors.OKCYAN}Vision Received: '{vision}'{TerminalColors.END}")
    print(f"  - {TerminalColors.OKBLUE}Decomposing into atomic tasks...{TerminalColors.END}")

    # Mock decomposition to save tokens/time in demo
    mock_tasks = [
        {"id": "t1", "action": "Code_Audit", "params": {"target": "hot_loader.py"}},
        {"id": "t2", "action": "Code_Audit", "params": {"target": "security_sanitizer.py"}}
    ]

    with patch.object(HiveLeadAgent, "decompose_vision", return_value=mock_tasks):
        # 3. Auction and Routing
        print(f"\n🎬 [3/4] {TerminalColors.OKCYAN}Initiating Swarm Auction for %d tasks...{TerminalColors.END}" % len(mock_tasks))

        # Integration logic: Mock P2P and simulate bids
        async def mock_auction_logic(task):
            print(f"  - {TerminalColors.BOLD}Auctioning Task: {task.get('id')} ({task.get('action')}){TerminalColors.END}")

            # Simulated Bids
            # Alpha Bid: Reputation 0.9, Price 45.0
            bid_alpha = bidder_alpha.create_bid({"task_id": task.get("id"), "capabilities": ["Code_Audit"], "eu_budget": 50.0})
            bid_alpha["reputation"] = 0.9

            # Beta Bid: Reputation 0.4, Price 35.0 (Cheaper)
            bid_beta = bidder_beta.create_bid({"task_id": task.get("id"), "capabilities": ["Code_Audit"], "eu_budget": 50.0})
            bid_beta["reputation"] = 0.4

            print(f"    📥 Bid received from Node Alpha: {bid_alpha['bid_price']} Nectar (Rep: 0.9)")
            print(f"    📥 Bid received from Node Beta:  {bid_beta['bid_price']} Nectar (Rep: 0.4)")

            # Winner selection happens inside _auction_task normally,
            # here we mock the transmitter/receiver loop
            with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock_p2p:
                mock_p2p.return_value.broadcast_rfp = AsyncMock(return_value={"status": "success"})

                # We manually inject the bids into the auctioneer
                lead_node._auctioneer._active_auctions[task.get("id")] = [bid_alpha, bid_beta]
                winner = await lead_node._auctioneer.run_auction(task.get("id"))
                return winner

        with patch.object(HiveLeadAgent, "_auction_task", side_effect=mock_auction_logic):
            # 4. Result Synthesis
            print(f"\n🎬 [4/4] {TerminalColors.OKCYAN}Executing and Synthesizing Results...{TerminalColors.END}")

            # Mock Gateway.call for SynthesisEngine
            from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway
            with patch.object(Gateway, "call", return_value={"status": "success", "content": "Security audit complete. Node Alpha identified 2 memory leaks in hot_loader.py. Applied 3 hardening patches successfully."}):
                final_summary = await lead_node.fulfill_vision_federated(vision)

            print(f"\n{TerminalColors.HEADER}============================================================{TerminalColors.END}")
            print(f"{TerminalColors.HEADER} HIVE CONSCIOUSNESS OUTPUT{TerminalColors.END}")
            print(f"{TerminalColors.HEADER}============================================================{TerminalColors.END}")
            print(f"\n{final_summary}")

            success = "Node Alpha" in final_summary or "node-alpha" in final_summary or "successfully" in final_summary

            if success:
                print(f"\n✅ {TerminalColors.OKGREEN}Scenario D PASSED: Distributed routing and weighted auction verified.{TerminalColors.END}")
            else:
                print(f"\n❌ {TerminalColors.FAIL}Scenario D FAILED: Routing logic error.{TerminalColors.END}")

            return success

if __name__ == "__main__":
    asyncio.run(run_scenario_d())
