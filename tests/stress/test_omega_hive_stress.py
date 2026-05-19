"""
---
Type: Stress Test
Status: ACTIVE
Version: 1.0.0
Layer: Cross-Node
Summary: 'Omega Hive Stress Test: High-concurrency auction and lock simulation.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Omega Hive Stress ≡ Test
# 内涵 ≝ {Test, Omega, Hive, Stress}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmegaHiveStress)}
# 功能 ⊢ {Test_Omega, Omega_Hive, Hive_Init}
# =============================================================================


import asyncio
import random
import time
from unittest.mock import patch

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Execution.organs.auctioneer import TaskAuctioneer
from organs.D_Execution.organs.bidder import TaskBidder
from organs.D_Gateway.organs.state_lock import DHTStateLock


class TerminalColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

class MockDHT:
    def __init__(self):
        self._store = {}
        self.get_count = 0
        self.set_count = 0

    async def get(self, key):
        self.get_count += 1
        await asyncio.sleep(random.uniform(0.01, 0.05)) # Simulate network latency
        return self._store.get(key)

    async def set(self, key, val):
        self.set_count += 1
        await asyncio.sleep(random.uniform(0.01, 0.05))
        self._store[key] = val
        return True

async def run_stress_test(num_visions=5, num_bidders=5):
    print(f"\n{TerminalColors.BOLD}🔥 Epoch Omega: Hive Concurrency & Resilience Stress Test{TerminalColors.END}")
    print(f"{TerminalColors.BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    # 1. Setup Environment
    dht = MockDHT()
    auctioneer = TaskAuctioneer(auction_window=0.5)

    bidders = [
        {"id": "node-rich", "eu": 1000.0, "rep": 0.95, "cap": ["Code", "Logic"]},
        {"id": "node-hungry", "eu": 50.0, "rep": 0.90, "cap": ["Code", "Logic"]},
        {"id": "node-expert", "eu": 200.0, "rep": 0.85, "cap": ["Security", "Logic"]},
        {"id": "node-malicious", "eu": 500.0, "rep": 0.20, "cap": ["Code", "Security"]},
        {"id": "node-standard", "eu": 150.0, "rep": 0.70, "cap": ["Logic"]}
    ]

    bidder_objs = []
    for b in bidders:
        obj = TaskBidder(node_id=b["id"])
        for c in b["cap"]:
            obj.add_capability(c)
        bidder_objs.append((obj, b))

    print(f"🎬 [1/3] Initializing Swarm with {num_bidders} diverse nodes...")

    # 2. Parallel Auction Stress
    print(f"🎬 [2/3] Simulating {num_visions} concurrent Vision decompositions...")

    async def simulate_vision_cycle(v_id):
        # Mock 3 tasks per vision
        tasks = [
            {"id": f"v{v_id}-t1", "action": "Code", "eu": 50.0},
            {"id": f"v{v_id}-t2", "action": "Security", "eu": 50.0},
            {"id": f"v{v_id}-t3", "action": "Logic", "eu": 50.0}
        ]

        results = []
        for t in tasks:
            # Broadcast RFP
            rfp = {"task_id": t["id"], "capabilities": [t["action"]], "eu_budget": t["eu"]}

            # Simulated Bidding Process
            active_bids = []
            for b_obj, b_meta in bidder_objs:
                # Mock Ledger for current bidder
                with patch("organs.D_Economy.organs.energy_ledger.get_ledger") as mock_l:
                    mock_l.return_value.get_balance.return_value = b_meta["eu"]
                    bid = b_obj.create_bid(rfp, load=random.uniform(0.1, 0.9))
                    if bid:
                        bid["reputation"] = b_meta["rep"]
                        active_bids.append(bid)

            # Winner selection
            winner = auctioneer.select_winner(active_bids)
            results.append(winner)

            # Lock Stress: Rapid acquire/release
            lock = DHTStateLock(dht=dht)
            lock_id = f"lock-{t['id']}"
            await lock.acquire(lock_id, "lead-node")
            await asyncio.sleep(0.01)
            await lock.release(lock_id, "lead-node")

        return results

    start_time = time.time()
    all_results = await asyncio.gather(*[simulate_vision_cycle(i) for i in range(num_visions)])
    end_time = time.time()

    # 3. Data Analysis
    print(f"\n{TerminalColors.HEADER}📊 STRESS TEST RESULTS{TerminalColors.END}")
    print(f"{TerminalColors.HEADER}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    flat_results = [item for sublist in all_results for item in sublist]
    total_tasks = len(flat_results)

    winner_counts = {}
    for r in flat_results:
        if r:
            node = r["node_id"]
            winner_counts[node] = winner_counts.get(node, 0) + 1

    print(f"⏱️  Duration: {end_time - start_time:.2f}s")
    print(f"📦 Total Tasks Processed: {total_tasks}")
    print(f"🔒 DHT Operations: {dht.get_count} Gets, {dht.set_count} Sets")

    print(f"\n{TerminalColors.BOLD}Winner Distribution:{TerminalColors.END}")
    for node, count in sorted(winner_counts.items(), key=lambda x: x[1], reverse=True):
        color = TerminalColors.OKGREEN if count > 0 else TerminalColors.FAIL
        print(f"  - {node:15}: {color}{count}{TerminalColors.END} wins ({(count/total_tasks)*100:.1f}%)")

    # Safety Check: Did node-malicious win anything?
    malicious_wins = winner_counts.get("node-malicious", 0)
    if malicious_wins == 0:
        print(f"\n🛡️  {TerminalColors.OKGREEN}Safety Check Passed: node-malicious was successfully filtered by Reputation weights.{TerminalColors.END}")
    else:
        print(f"\n⚠️  {TerminalColors.WARNING}Safety Check Warning: node-malicious won {malicious_wins} tasks. Weights may need tuning.{TerminalColors.END}")

    print(f"\n✅ {TerminalColors.OKGREEN}Stress test complete.{TerminalColors.END}")

if __name__ == "__main__":
    asyncio.run(run_stress_test(num_visions=10))
