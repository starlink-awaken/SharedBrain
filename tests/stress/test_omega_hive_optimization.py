"""
---
Type: Stress Test
Status: ACTIVE
Version: 1.1.0
Layer: Cross-Node
Summary: 'Hive Market Optimization Test: Verifying anti-starvation and dynamic pricing.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Omega Hive Optimization ≡ Test
# 内涵 ≝ {Test, Omega, Hive, Optimization}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmegaHiveOptimization)}
# 功能 ⊢ {Test_Omega, Omega_Hive, Hive_Init}
# =============================================================================


import asyncio
from unittest.mock import patch

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Execution.organs.auctioneer import TaskAuctioneer
from organs.D_Execution.organs.bidder import TaskBidder


class TerminalColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

async def run_optimization_test(num_visions=20):
    print(f"\n{TerminalColors.BOLD}⚖️  Epoch Omega: Hive Market Fairness & Optimization Test{TerminalColors.END}")
    print(f"{TerminalColors.BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    # 1. Setup Environment
    auctioneer = TaskAuctioneer(auction_window=0.1, epsilon=0.1) # 10% exploration for faster validation

    bidders_meta = [
        {"id": "node-rich", "eu": 1000.0, "rep": 0.95, "cap": ["Code", "Logic"]},
        {"id": "node-hungry", "eu": 50.0, "rep": 0.90, "cap": ["Code", "Logic"]},
        {"id": "node-expert", "eu": 200.0, "rep": 0.85, "cap": ["Security", "Logic"]},
        {"id": "node-standard", "eu": 150.0, "rep": 0.70, "cap": ["Logic"]}
    ]

    bidder_objs = {}
    for b in bidders_meta:
        obj = TaskBidder(node_id=b["id"])
        for c in b["cap"]:
            obj.add_capability(c)
        bidder_objs[b["id"]] = (obj, b)

    print(f"🎬 [1/2] Simulating {num_visions} Vision cycles with Dynamic Pricing...")

    winner_counts = {b["id"]: 0 for b in bidders_meta}
    total_tasks = 0

    for v_id in range(num_visions):
        # 3 tasks per vision
        tasks = [
            {"id": f"v{v_id}-t1", "action": "Code", "eu": 50.0},
            {"id": f"v{v_id}-t2", "action": "Security", "eu": 50.0},
            {"id": f"v{v_id}-t3", "action": "Logic", "eu": 50.0}
        ]

        for t in tasks:
            total_tasks += 1
            rfp = {"task_id": t["id"], "capabilities": [t["action"]], "eu_budget": t["eu"]}

            active_bids = []
            for _b_id, (b_obj, b_meta) in bidder_objs.items():
                with patch("organs.D_Economy.organs.energy_ledger.get_ledger") as mock_l:
                    mock_l.return_value.get_balance.return_value = b_meta["eu"]
                    bid = b_obj.create_bid(rfp, load=0.5)
                    if bid:
                        bid["reputation"] = b_meta["rep"]
                        active_bids.append(bid)

            # 2. Auction
            winner = auctioneer.select_winner(active_bids)

            # 3. Feedback Loop
            if winner:
                w_id = winner["node_id"]
                winner_counts[w_id] += 1

                # Winner records win, others record loss
                for b_id, (b_obj, _) in bidder_objs.items():
                    if b_id == w_id:
                        b_obj.record_win()
                    else:
                        b_obj.record_loss()

    # 4. Results
    print(f"\n{TerminalColors.HEADER}📊 OPTIMIZATION RESULTS{TerminalColors.END}")
    print(f"{TerminalColors.HEADER}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    print(f"📦 Total Tasks Processed: {total_tasks}")

    all_valid_nodes_won = True
    for node, count in sorted(winner_counts.items(), key=lambda x: x[1], reverse=True):
        win_pct = (count/total_tasks)*100
        color = TerminalColors.OKGREEN if count > 0 else TerminalColors.FAIL
        print(f"  - {node:15}: {color}{count}{TerminalColors.END} wins ({win_pct:.1f}%)")

        if count == 0:
            all_valid_nodes_won = False

    if all_valid_nodes_won:
        print(f"\n🌟 {TerminalColors.OKGREEN}Success: Anti-starvation verified! All active nodes secured tasks.{TerminalColors.END}")
    else:
        print(f"\n⚠️  {TerminalColors.WARNING}Partial Success: Some nodes are still starving. Weights may need more tuning.{TerminalColors.END}")

    return winner_counts

if __name__ == "__main__":
    asyncio.run(run_optimization_test(num_visions=30)) # 90 tasks total
