"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Omni Evolution Full Cycle ≡ Test
# 内涵 ≝ {Test, Omni, Evolution, Full, Cycle}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmniEvolutionFullCycle)}
# 功能 ⊢ {Test_Omni, Omni_Evolution, Evolution_Init}
# =============================================================================
# test_omni_evolution_full_cycle.py
import json
import shutil
import unittest
from pathlib import Path

from organs.D_Economy.organs.energy_ledger import Ledger, MetabolicMode
from organs.D_Execution.organs.structural_merger import StructuralMerger


class TestOmniEvolutionFullCycle(unittest.TestCase):
    """
    全域演进 E2E 连通性测试：
    模拟 能量受限 -> 熔断 -> 补能 -> 成功演进 的全生命周期。
    """

    def setUp(self):
        self.test_root = Path("tmp_e2e_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()

        # 初始化 master 空间
        self.master_dir = self.test_root / "master"
        self.master_dir.mkdir()
        self.master_path = self.master_dir / "master_logic.py"
        self.master_path.write_text("def core(): pass\n", encoding="utf-8")

        # 配置专属的 Merger
        self.merger = StructuralMerger(master_root=self.master_dir)

        # 强制重置单例并配置极低能量
        from organs.D_Economy.organs.energy_ledger import reset_ledger
        self.db_path = self.test_root / "test_ledger.db"
        
        import os
        os.environ["BOS_ECONOMY_DB"] = str(self.db_path)
        reset_ledger()

        self.ledger = Ledger
        self.ledger.initialize(initial_balance=5.0, force=True)
        self.ledger.mode = MetabolicMode.STRICT

    def tearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_metabolic_constrained_evolution(self):
        print("\n🚀 [E2E] 启动全域演进综合演练...")

        # 1. 发起高能耗调用 (期望熔断)
        print("⚡ [E2E] 场景 1: 能量受限环境下的任务触发...")
        starved = False
        # 直接通过 call 触发 Ledger 内部的熔断逻辑
        for i in range(10):
            res = self.ledger.call("consume", {"amount": 2.0, "reason": f"Heavy Op {i}"})
            if res["status"] == "error" and res.get("error_type") == "STARVATION":
                starved = True
                print(f"✅ 捕获到预期熔断: {res['message']}")
                break

        self.assertTrue(starved, "未能触发代谢熔断")

        # 2. 模拟外部补能
        print("🍯 [E2E] 场景 2: 向系统注入 Nectar...")
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        with PersistenceProvider.get_connection(str(self.db_path)) as conn:
            conn.execute(
                "UPDATE eu_ledger SET balance_after = balance_after + 1000.0 WHERE id = (SELECT max(id) FROM eu_ledger)"
            )

        new_balance = self.ledger.get_balance()
        print(f"✅ 补能完成，当前余额: {new_balance} EU")
        self.assertGreater(new_balance, 500.0)

        # 3. 模拟成功合并演进
        print("🎵 [E2E] 场景 3: 重新执行重构与物理合并...")
        staging_dir = self.test_root / "staging"
        staging_dir.mkdir()

        # 写入变更内容
        new_content = "def core():\n    print('Evolved')\n\ndef new_skill():\n    pass\n"
        (staging_dir / "master_logic.py").write_text(new_content, encoding="utf-8")

        # 写入元数据
        meta = {"task_id": "EVO-001", "modified_files": ["master_logic.py"], "added_files": []}
        (staging_dir / ".diff_meta.json").write_text(json.dumps(meta))

        # 执行合并
        res = self.merger.merge_staging(staging_dir)
        self.assertEqual(res["status"], "success")
        print(f"✅ 合并器执行结果: {res['data']['merged']}")

        # 验证物理文件内容
        final_content = self.master_path.read_text(encoding="utf-8")
        print("\n--- Final Merged Content ---")
        print(final_content)
        print("----------------------------\n")

        self.assertIn("new_skill", final_content)
        self.assertIn("Evolved", final_content)

        print("✅ 全周期连通性验证成功：系统具备受控的自我演化能力。")


if __name__ == "__main__":
    unittest.main()
