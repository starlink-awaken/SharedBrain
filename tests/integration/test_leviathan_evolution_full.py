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
# Test Leviathan Evolution Full ≡ Test
# 内涵 ≝ {Test, Leviathan, Evolution, Full}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLeviathanEvolutionFull)}
# 功能 ⊢ {Test_Leviathan, Leviathan_Evolution, Evolution_Init}
# =============================================================================

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(__file__).parent.parent.parent.resolve()
os.environ.setdefault("BOS_ROOT", str(BOS_ROOT))

_DEP_PATHS = [
    BOS_ROOT / "nucleus/Z-Microkernel/organs",
    BOS_ROOT / "nucleus/Z-Spore/engine",
    BOS_ROOT / "organs/D-Execution/organs",
    BOS_ROOT / "organs/D-Execution/organs/engine",
    BOS_ROOT / "organs/D-Economy/organs",
    BOS_ROOT / "organs/D-Genesis/organs",
    BOS_ROOT / "organs/D-Immunity/organs",
]
for _p in _DEP_PATHS:
    _s = str(_p)
    if _s not in sys.path:
        sys.path.append(_s)

from cognitive_gateway import CognitiveGateway
from energy_ledger import EnergyLedger
from intent_digestor import IntentDigestor
from intent_particle import IntentParticle, MetabolicStage
from metabolic_lock import MetabolicLock
from metabolic_monitor import MetabolicMonitor
from refactoring_engine import RefactoringEngine


class TestLeviathanEvolutionFull(unittest.TestCase):
    def test_strategic_evolution_loop(self):
        """测试利维坦战略演化全回路"""
        print("\n🏆 [System] 启动利维坦战略演化集成校验...")

        # 1. 初始化组件
        mock_ledger = MagicMock(spec=EnergyLedger)
        mock_ledger.get_balance.return_value = 50000.0

        test_db = "tests/system/test_evolution.db"
        if os.path.exists(test_db):
            os.remove(test_db)

        lock = MetabolicLock()
        digestor = IntentDigestor(db_path=test_db)
        digestor.lock = lock  # 注入锁

        # 2. 模拟研磨过程中的安全检查 (Phase 1)
        intent = "重构系统的核心总线逻辑"
        root = digestor.ingest(intent)

        # 模拟 LLM 返回了一个循环依赖的任务链
        circular_particles = [
            IntentParticle(id="P1", dependencies=["P2"]),
            IntentParticle(id="P2", dependencies=["P1"]),
        ]

        with patch.object(digestor, "_dynamic_decomposition", return_value=circular_particles):
            res = digestor.digest(root, use_llm=True)
            self.assertEqual(len(res), 0)
            print("✅ [Security] 成功拦截循环依赖死锁")

        # 3. 混合搜索校验 (Phase 2)
        mock_hub = MagicMock()
        mock_hub.call.return_value = {"status": "success", "data": "OK"}

        test_cog_db = "tests/system/test_cognitive_evolution.db"
        if os.path.exists(test_cog_db):
            os.remove(test_cog_db)

        with patch("cognitive_gateway.Hub", mock_hub):
            gateway = CognitiveGateway(db_path=test_cog_db)
            # 注入一个 mock 节点
            with gateway._get_connection() as conn:
                conn.execute(
                    "INSERT INTO cognitive_pools VALUES (?,?,?,?,?,?,?,?,?,?)",
                    ("m1", "s1", "p1", 9.0, 0.01, 0, "gen", 1.0, "ONLINE", 0),
                )

            # 模拟向量搜索
            gateway._indexer = MagicMock()
            gateway._indexer.search.return_value = [("nucleus/Z-Core", 0.95, "Core logic")]
            gateway._compressor = MagicMock()
            gateway._compressor.compress.return_value = "HIFI_INJECTED_CONTEXT"

            gateway.call("Analyze this", seed_node_ids=["organs/D-Execution"])

            # 验证 Prompt 包含了混合上下文
            args, _ = mock_hub.call.call_args
            prompt = args[2]["prompt"]
            self.assertIn("HIFI_INJECTED_CONTEXT", prompt)
            print("✅ [Precision] 混合语义插管验证通过")

        # 4. 动态计费校验 (Phase 3)
        monitor = MetabolicMonitor(mock_ledger)
        particle = IntentParticle(
            id="P_REAL", assigned_role="agent-1", stage=MetabolicStage.SYNTHESIZED
        )
        particle.usage = {"prompt_tokens": 1000, "completion_tokens": 500}

        monitor.settle(particle)
        # 预期扣费: (1000+500) * 0.001 = 1.5 EU
        mock_ledger.deduct_usage.assert_called()
        args = mock_ledger.deduct_usage.call_args[1]
        self.assertEqual(args["usage"]["prompt_tokens"], 1000)
        print("✅ [Economy] Token 感知型结算回路验证通过")

        # 5. 逻辑手术校验 (Phase 4)
        engine = RefactoringEngine()
        with patch("cognitive_gateway.Gateway") as mock_gw:
            mock_gw.call.return_value = {"status": "success", "content": "class Clean: pass"}
            surgery_res = engine.perform_surgery("class Messy: pass", gateway=mock_gw)
            self.assertEqual(surgery_res, "class Clean: pass")
            print("✅ [Depth] 深度逻辑手术流程验证通过")

        # 清理
        if os.path.exists(test_db):
            os.remove(test_db)
        if os.path.exists(test_cog_db):
            os.remove(test_cog_db)


if __name__ == "__main__":
    unittest.main()
