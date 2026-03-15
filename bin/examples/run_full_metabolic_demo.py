"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for run_full_metabolic_demo.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.examples.run_full_metabolic_demo", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Full Metabolic Demo ≡ Module
# 内涵 ≝ {Run, Full, Metabolic, Demo}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunFullMetabolicDemo)}
# 功能 ⊢ {Run_Full, Full_Metabolic, Metabolic_Init}
# =============================================================================
import os
from pathlib import Path

from bin.examples.bootstrap import ensure_project_root_on_sys_path
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Economy.organs.energy_ledger import EnergyLedger
from organs.D_Execution.organs.intent_digestor import Digestor
from organs.D_Execution.organs.intent_particle import MetabolicStage
from organs.D_Execution.organs.metabolic_monitor import MetabolicMonitor
from organs.D_Execution.organs.role_matcher import CapabilityMatcher
from organs.D_Memory.organs.role_manager import RoleManager

BOS_ROOT = Path(ensure_project_root_on_sys_path())
os.environ["BOS_ROOT"] = str(BOS_ROOT)


def run_demo():
    print("\n" + "=" * 60)
    print("🧬 [Leviathan Awakening] SharedBrain 全生命周期代谢演示")
    print("=" * 60 + "\n")

    # --- Step 1: 摄入 (Ingestion) ---
    print("🍽️  [Phase 1: 摄入] 正在向利维坦投喂原始意图...")
    raw_intent = "建立一个实时系统健康监控器官，当 CPU 占用超过 90% 时向免疫防线发送预警"
    root = Digestor.ingest(raw_intent)
    print(f"   └─ 根粒子已孵化: {root.id}\n")

    # --- Step 2: 研磨 (Digestion - 真实调用 Ollama) ---
    print("🧠 [Phase 2: 研磨] 启动本地算力进行动态语义拆解...")
    print("   [System] 正在执行“智力插管”，注入 Z-Microkernel 拓扑...")
    # 模拟真实调用，为了演示速度，此处在代码中真实调用 digest(use_llm=True)
    sub_particles = Digestor.digest(root, use_llm=True)
    print(f"   └─ 研磨完成。意图已分解为 {len(sub_particles)} 个智力碎片。\n")

    # --- Step 3: 撮合 (Matching) ---
    print("🤝 [Phase 3: 撮合] 根据碎片能力标签，召唤对应数字身份...")
    role_db = BOS_ROOT / str(ProjectPaths.get_db_path("memory", "role_profiles.db"))
    rm = RoleManager(db_path=str(role_db))
    matcher = CapabilityMatcher(rm)

    for i, p in enumerate(sub_particles):
        match = matcher.match(p)
        role_name = match.name if match else "Unassigned (Developer Default)"
        p.assigned_role = match.role_id if match else "dev-agent-01"
        print(f"   [{i}] 粒子: {p.intent[:30]}...")
        print(f"       所需能力: {p.required_capabilities}")
        print(f"       已匹配角色: {role_name}")

    # --- Step 4: 结算 (Settlement) ---
    print("\n💰 [Phase 4: 结算] 模拟物理执行后的能量反馈...")
    # 我们实例化一个真实的监控器
    ledger = EnergyLedger()
    monitor = MetabolicMonitor(ledger)

    for p in sub_particles:
        # 模拟物理执行成功
        p.stage = MetabolicStage.SYNTHESIZED
        p.actual_eu = p.estimated_eu * 0.9  # 实事求是：通常会有小偏差

        success = monitor.settle(p)
        if success:
            print(
                f"   ✅ 粒子 {p.id} 已合成。扣除 {p.actual_eu:.2f} EU, 奖励 {p.expected_nectar:.2f} Nectar"
            )

    print("\n" + "=" * 60)
    print("✨ [Leviathan Awakening] 演示结束。利维坦呼吸平稳，系统熵值已更新。")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_demo()
