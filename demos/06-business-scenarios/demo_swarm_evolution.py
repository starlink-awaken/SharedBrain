"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Swarm Evolution ≡ Module
# 内涵 ≝ {Demo, Swarm, Evolution}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoSwarmEvolution)}
# 功能 ⊢ {Demo_Swarm, Swarm_Evolution, Evolution_Init}
# =============================================================================
import asyncio
import importlib.util
import os
from pathlib import Path

import yaml

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(os.getcwd())

from bin.devtools.arena_engine import ArenaEngine
from nucleus.Z_Spore.interfaces.role import Role
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.intent_particle import MetabolicStage, VisionParticle
from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator
from organs.D_Execution.organs.vision_metabolizer import VisionMetabolizer
from organs.D_Memory.organs.fact_graph import get_fact_graph


async def run_swarm_demo():
    print("=" * 60)
    print("🐝 启动蜂群模式：深度项目治理与自主演进 🐝")
    print("=" * 60)

    # 1. 灵魂注入 (Possession Mode)
    print("\n[1/6] 🎭 载入系统架构师 (Master) 灵魂...")
    soul_yaml = """
    identity:
      name: "Neo"
      role_id: "W-MASTER-NEO"
    characteristics:
      personality: "Strict, visionary, and systemic"
      constraints: ["Always verify architecture alignment"]
    capabilities: ["architecture", "review", "management"]
    """
    soul_data = yaml.safe_load(soul_yaml)
    master_role = Role(soul_data)
    print(f"  ✅ 成功附身角色: {master_role.role_id} - {master_role.soul.characteristics['personality']}")

    # 2. 发起愿景 (Vision Initiation)
    print("\n[2/6] 👁️  接收高层愿景...")
    vision_text = "开发一个支持断点续传的去中心化 P2P 气象数据共享节点"
    vision = VisionParticle(
        intent=vision_text,
        stage=MetabolicStage.INGESTED,
    )
    print(f"  🌟 愿景生成: {vision.id} -> {vision.intent}")

    # 3. 愿景代谢与分形拆解 (Vision Metabolism)
    print("\n[3/6] 🧬 触发愿景代谢，生成分形任务流...")
    metabolizer = VisionMetabolizer()
    tasks = metabolizer.decompose(vision)
    for i, t in enumerate(tasks):
        print(f"  ▸ 拆解子任务 {i+1}: {t.intent} (阶段: {t.stage.value})")

    # 4. 角色分化与招募 (Role Differentiation)
    print("\n[4/6] 👥 为子任务招募或动态分化蜂群角色...")
    orchestrator = SemanticOrchestrator()
    for t in tasks:
        orchestrator.assign_role(t)
        print(f"  ✓ 任务 [{t.intent[:15]}...] -> 分配至执行结: {t.assigned_role}")

    # 5. 交响乐执行 (Symphony Execution)
    print("\n[5/6] 🎵 启动交响乐协议 (Symphony Protocol)...")
    art_orch = ArterialOrchestrator()
    # Mocking Master for demo output purposes
    art_orch._master_worker = master_role.role_id

    # We simulate a successful run through the 4 phases
    print("  ⚓ [Phase 1: Anchoring] 正在对齐项目目标与架构标准...")
    get_fact_graph().add_fact(vision.id, "produces", "ART-PRD-001", {"description": "Product Requirements Document"})

    print("  🏗️ [Phase 2: Scaffolding] 正在构建基础设施与工作区沙盒...")
    get_fact_graph().add_fact(vision.id, "produces", "ART-ENV-001", {"description": "Git Worktree Sandboxes Setup"})

    print("  ⚙️ [Phase 3: Implementation] 蜂群节点异步协作编码中...")
    get_fact_graph().add_fact(vision.id, "has_task", tasks[0].id, {})
    get_fact_graph().add_fact(tasks[0].id, "produces", "ART-CODE-001", {"description": "P2P Net Module"})
    get_fact_graph().add_fact(tasks[0].id, "learned", "EXP-001", {"experience": "gRPC streams are faster than HTTP long polling for large files"})

    print("  ✨ [Phase 4: Polishing] Master 节点代码审查与安全审计...")
    print(f"  ⚖️ [{master_role.role_id}] 审核通过。")

    # 6. 复盘、固化与回溯 (Retrospective & Solidification)
    print("\n[6/6] 🏛️ 触发 B-OS Arena 全局审议与 D-Genesis 知识固化...")
    arena = ArenaEngine()
    report = arena.perform_final_review(vision.id)

    if report["verdict"] == "PASSED":
        print("  🏆 演习通过！准备提取架构规范固化至 Z-Spore...")
        # Trigger evolver
        from organs.D_Genesis.organs.autonomous_evolver import Evolver

        Evolver.solidify_knowledge_to_archetype(report)

        # Trigger economy
        from organs.D_Economy.organs.energy_ledger import Ledger

        Ledger.adjust_worker_leverage(master_role.role_id, delta=0.15)
        print(f"  📈 已上调执行结 {master_role.role_id} 的经济杠杆。")

    print("\n" + "=" * 60)
    print("🎉 深度治理项目全周期演示完成 🎉")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(run_swarm_demo())
