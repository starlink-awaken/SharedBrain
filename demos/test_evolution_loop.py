"""
---
Type: Experiment
Status: ACTIVE
Summary: End-to-end Deliberation & Evolution Loop Experiment (Omega Phase).
---
"""
import asyncio
import os
import sys
from pathlib import Path

# Add project root to sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

# Ensure sub-packages are discoverable
if str(REPO_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure") not in sys.path:
    sys.path.insert(1, str(REPO_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"))

from organs.D_Governance.organs.committee_hall import CommitteeHall, RFC, RFCStatus, DecisionMode
from organs.D_Genesis.organs.auto_healer import AutoHealer

async def run_evolution_experiment():
    print("🚀 [Experiment] Starting Sovereign Evolution Loop...")
    hall = CommitteeHall()
    healer = AutoHealer()
    
    # 1. 提出 RFC
    rfc = RFC(
        title="Vector Clock LRU Cache Implementation",
        description="Add a lru_cache to _parse_vc to reduce JSON overhead in FactGraph.",
        proposer="@Builder",
        domain="memory",
        impact_level="high"
    )
    rfc_id = hall.submit_rfc(rfc)
    print(f"✅ [RFC] Submitted: {rfc_id}")
    
    # 2. 角色审议 (Simulation of mirror perspective)
    print("🧠 [Deliberation] Roles are evaluating...")
    hall.cast_vote(rfc_id, "@Builder", "approve", "Necessary for high-load swarm sync.")
    hall.cast_vote(rfc_id, "@Devil", "approve", "Safe as long as cache size is bounded.")
    hall.cast_vote(rfc_id, "@Sage", "approve", "Aligns with Omni-Blueprint efficiency goals.")
    
    # 3. 委员会决策
    if hall.evaluate_rfc(rfc_id, mode=DecisionMode.CONSENSUS):
        print(f"🏛️ [Consensus] RFC {rfc_id} APPROVED.")
        
        # 4. 触发自愈/重构沙盒验证
        print("🩺 [Healing] Initiating sandbox validation...")
        # 我们针对 FactGraph 进行一次模拟“自愈”动作
        target_file = "organs/D-Memory/organs/fact_graph.py"
        # 模拟生成的补丁代码 (在此实验中我们仅验证 Healer 能否正确拉起测试)
        with open(target_file, "r") as f:
            current_code = f.read()
            
        res = await healer.heal("Performance issue in VC parsing", target_file)
        
        if res["status"] == "success":
            print(f"✨ [Evolution] Evolution Successful! Report: {res['report']}")
            # 标记为已实装
            hall.get_rfc(rfc_id).status = RFCStatus.IMPLEMENTED
            return True
    
    print("❌ [Evolution] Evolution failed or rejected.")
    return False

if __name__ == "__main__":
    asyncio.run(run_evolution_experiment())
