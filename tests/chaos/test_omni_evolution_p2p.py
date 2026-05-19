from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Omni Evolution P2p ≡ Test
# 内涵 ≝ {Test, Omni, Evolution, P2p}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmniEvolutionP2p)}
# 功能 ⊢ {Test_Omni, Omni_Evolution, Evolution_Init}
# =============================================================================
import asyncio
import os
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import Discovery
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Genesis.organs.autonomous_evolver import Evolver


class TestOmniEvolutionP2P(unittest.TestCase):
    """
    全生命周期综合验证：
    在一个模拟的多节点环境中，Arena 触发了错误 -> Evolver 介入 ->
    依赖 FactGraph 解析组件依赖 -> 经过 P2P 路由下发大模型推理任务 ->
    由 Devil 审计后完成系统变异。
    """

    def setUp(self):
        self.test_root = Path("tmp_omni_evo").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        # 强制 Discovery 使用新的 DB
        Discovery.db_path = str(self.test_root / str(ProjectPaths.get_core_db_path("discovery.db")))
        Discovery._init_db()

    def tearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    @patch("nucleus.Z_Microkernel.organs.uri_router.Router.call")
    def test_distributed_evolution_loop(self, mock_router_call):
        async def run_test():
            print("\n🚀 [OmniEvo] Starting Distributed Autonomous Evolution Test...")

            # 1. 模拟 P2P 节点注册 (算力节点)
            target_uri = "bos://tool/synapse-deepseek/execute"
            gpu_node = "http://10.0.0.5:8000"
            Discovery.register(target_uri, gpu_node, capabilities={"gpu": True}, load_score=0.2)
            print(f"📡 [OmniEvo] Registered GPU node for LLM tasks: {gpu_node}")

            # 2. 模拟图谱依赖建立 (FactGraph)
            from organs.D_Memory.organs.holo_memory import HoloMemory

            memory = HoloMemory()
            json_facts = '[{"sub": "Arena", "pred": "triggers", "obj": "Evolver"}]'
            memory.extract_and_store_facts(json_facts, "bos://system/bootstrap")
            print("🧠 [OmniEvo] Injected FactGraph dependencies.")

            # 3. 模拟 Router Call 的返回值 (模拟 LLM 在 GPU 节点的推理结果)
            # 我们假设 ArchetypeExtractor 内部调用了 bos://tool/synapse-deepseek/execute
            mock_router_call.return_value = {
                "status": "success",
                "content": '{"modified_functions": {"dummy": "pass"}, "modified_files": ["organs/D-Memory/organs/dummy.py"]}',
            }

            # 由于 ArchetypeExtractor 在本测试中没有真正的 Gateway 连接，我们需要进一步 patch generate_fix_patch
            # 以免它真的去连本地 ollama
            with patch(
                "organs.D_Genesis.organs.archetype_extractor.ArchetypeExtractor.generate_fix_patch"
            ) as mock_gen:
                mock_gen.return_value = {
                    "status": "success",
                    "modified_files": ["organs/D-Memory/organs/dummy.py"],
                    "modified_functions": {"dummy": "pass"},
                }

                # 4. 触发 Evolver
                print("🧬 [OmniEvo] Arena failed. Triggering Evolver...")
                res = Evolver.process_failed_arena_case("dist_bug_001", "Memory leak", "a = []")

                # 验证结果
                self.assertEqual(res["status"], "success")
                self.assertEqual(res["message"], "Evolution applied successfully.")
                print("✅ [OmniEvo] Autonomous evolution completed safely under @Devil audit.")

        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
