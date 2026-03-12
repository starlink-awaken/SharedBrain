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
# Test Evolver Solidification ≡ Test
# 内涵 ≝ {Test, Evolver, Solidification}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEvolverSolidification)}
# 功能 ⊢ {Test_Evolver, Evolver_Solidification, Solidification_Init}
# =============================================================================
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))

from autonomous_evolver import AutonomousEvolver


class TestEvolverSolidification(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        os.environ["BOS_ROOT"] = self.test_dir.name
        self.evolver = AutonomousEvolver()

    def tearDown(self):
        self.test_dir.cleanup()

    def test_solidify_knowledge_success(self):
        """测试高质量愿景能够被成功固化为 Archetype"""
        report = {
            "vision_id": "VIS-TEST-100",
            "metrics": {"holographic_score": 3.5, "artifact_count": 2},
            "verdict": "PASSED",
        }

        res = self.evolver.solidify_knowledge_to_archetype(report)
        self.assertEqual(res["status"], "success")

        # 验证文件是否存在
        path = res["path"]
        self.assertTrue(os.path.exists(path))

        with open(path) as f:
            data = json.load(f)
            self.assertEqual(data["origin_vision"], "VIS-TEST-100")
            self.assertEqual(data["performance_score"], 3.5)

    def test_solidify_knowledge_skipped(self):
        """测试低质量愿景固化被跳过"""
        report = {"vision_id": "VIS-FAIL-999", "metrics": {"holographic_score": 0.5}}
        res = self.evolver.solidify_knowledge_to_archetype(report)
        self.assertEqual(res["status"], "skipped")


if __name__ == "__main__":
    unittest.main()
