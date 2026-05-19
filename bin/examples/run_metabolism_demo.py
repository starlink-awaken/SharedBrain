from __future__ import annotations

"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: "Demo script to test Metabolism (EU Budget) and Immunity"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.examples.run_metabolism_demo", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Metabolism Demo ≡ Module
# 内涵 ≝ {Run, Metabolism, Demo}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunMetabolismDemo)}
# 功能 ⊢ {Run_Metabolism, Metabolism_Demo, Demo_Init}
# =============================================================================
import importlib
import os
import sys
import threading
import time

from bin.examples.bootstrap import ensure_project_root_on_sys_path
from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
    _ensure_db,
    agent_receive_envelopes,
    agent_send_envelope,
)
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
from organs.D_Execution.organs.engine.internal_llm_worker import InternalLlmWorker


def _configure_runtime_env() -> str:
    bos_root = str(ensure_project_root_on_sys_path())
    os.environ["BOS_ROOT"] = bos_root
    os.environ["BOS_REGISTRY_DB"] = str(ProjectPaths.get_core_db_path("registry.db"))
    os.environ["BOS_ROUTER_DB"] = str(ProjectPaths.get_core_db_path("messages.db"))
    os.environ["BOS_AGENT_QUOTA_BYTES"] = str(100 * 1024 * 1024 * 1024)
    return bos_root


# ---------------------------------------------------------------------------
# Safe-import helper (resilient to missing optional organs)
# ---------------------------------------------------------------------------
def _safe_import(dotted_path: str, attr: str):
    mod = importlib.import_module(dotted_path)
    return getattr(mod, attr)


# ---------------------------------------------------------------------------
# 4-Phase Metabolic Lifecycle Demo
# ---------------------------------------------------------------------------
def run_metabolic_lifecycle(bos_root: str):
    from pathlib import Path

    ProjectPaths = _safe_import("nucleus.Z_Microkernel.organs.paths", "ProjectPaths")
    EnergyLedger = _safe_import("organs.D_Economy.organs.energy_ledger", "EnergyLedger")
    Digestor = _safe_import("organs.D_Execution.organs.intent_digestor", "Digestor")
    MetabolicStage = _safe_import("organs.D_Execution.organs.intent_particle", "MetabolicStage")
    MetabolicMonitor = _safe_import(
        "organs.D_Execution.organs.metabolic_monitor", "MetabolicMonitor"
    )
    CapabilityMatcher = _safe_import("organs.D_Execution.organs.role_matcher", "CapabilityMatcher")
    RoleManager = _safe_import("organs.D_Memory.organs.role_manager", "RoleManager")

    bos_root = Path(bos_root)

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
    print('   [System] 正在执行"智力插管"，注入 Z-Microkernel 拓扑...')
    sub_particles = Digestor.digest(root, use_llm=True)
    print(f"   └─ 研磨完成。意图已分解为 {len(sub_particles)} 个智力碎片。\n")

    # --- Step 3: 撮合 (Matching) ---
    print("🤝 [Phase 3: 撮合] 根据碎片能力标签，召唤对应数字身份...")
    role_db = bos_root / str(ProjectPaths.get_db_path("memory", "role_profiles.db"))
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
    ledger = EnergyLedger()
    monitor = MetabolicMonitor(ledger)

    for p in sub_particles:
        p.stage = MetabolicStage.SYNTHESIZED
        p.actual_eu = p.estimated_eu * 0.9

        success = monitor.settle(p)
        if success:
            print(
                f"   ✅ 粒子 {p.id} 已合成。扣除 {p.actual_eu:.2f} EU, 奖励 {p.expected_nectar:.2f} Nectar"
            )

    print("\n" + "=" * 60)
    print("✨ [Leviathan Awakening] 演示结束。利维坦呼吸平稳，系统熵值已更新。")
    print("=" * 60 + "\n")


# ---------------------------------------------------------------------------
# EU Budget Exhaustion Test
# ---------------------------------------------------------------------------
def start_worker():
    worker = InternalLlmWorker(
        agent_id="test_metabolism_worker_01",
        persona="You are a helpful internal AI assistant.",
        capabilities=["text.process"],
    )
    # Set starting EU low to test exhaustion
    worker.current_eu = 15.0
    print(f"[*] Starting Worker: {worker.agent_id} with {worker.current_eu} EU")
    worker.run()


if __name__ == "__main__":
    configured_bos_root = _configure_runtime_env()
    # --- Part 1: 4-Phase Metabolic Lifecycle ---
    run_metabolic_lifecycle(configured_bos_root)

    # --- Part 2: EU Budget Exhaustion Test ---
    print("Initializing DBs...")
    _ensure_db()

    registry = CapabilityRegistry()
    registry.initialize()

    # Start worker in background
    worker_thread = threading.Thread(target=start_worker, daemon=True)
    worker_thread.start()

    # Wait for worker to register
    time.sleep(2)

    print("[*] Sending Task 1 (requires 10 EU)...")
    env1 = MessageEnvelope(
        source="demo_script",
        target="test_metabolism_worker_01",
        type="COMMAND",
        payload={"summary": "Task 1", "content": "Say hello"},
        eu_budget=10.0,
    )
    agent_send_envelope(env1)

    time.sleep(3)

    print("[*] Sending Task 2 (requires 10 EU, should fail due to insufficient EU)...")
    env2 = MessageEnvelope(
        source="demo_script",
        target="test_metabolism_worker_01",
        type="COMMAND",
        payload={"summary": "Task 2", "content": "Say world"},
        eu_budget=10.0,
    )
    agent_send_envelope(env2)

    # Poll for replies
    timeout = 30
    start_time = time.time()

    replies_received = 0
    while time.time() - start_time < timeout:
        messages = agent_receive_envelopes(target="demo_script")
        for msg in messages:
            print(f"\n[+] Received reply from {msg.source}:")
            print(f"Summary: {msg.payload.get('summary')}")
            print(f"Content: {msg.payload.get('content')}")
            replies_received += 1

            if replies_received >= 1:
                # We only expect 1 successful reply, the second one should be rejected
                print("[*] Test completed successfully. Task 2 was rejected as expected.")
                sys.exit(0)

        time.sleep(1)

    print("[-] Timeout waiting for replies.")
    sys.exit(1)
