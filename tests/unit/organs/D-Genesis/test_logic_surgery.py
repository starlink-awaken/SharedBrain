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
# Test Logic Surgery ≡ Test
# 内涵 ≝ {Test, Logic, Surgery}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestLogicSurgery)}
# 功能 ⊢ {Test_Logic, Logic_Surgery, Surgery_Init}
# =============================================================================
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# ── 标准导入 ─────────────────────────────────────────────────

# 由于 conftest.py 已经配置了 sys.path，我们可以直接导入
try:
    from refactoring_engine import RefactoringEngine
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent.parent

    # nucleus/Z-Microkernel/organs
    microkernel_path = root_path / "nucleus/Z-Microkernel/organs"
    if str(microkernel_path) not in sys.path:
        sys.path.insert(0, str(microkernel_path))

    # organs/D-Genesis/organs
    genesis_path = root_path / "organs/D-Genesis/organs"
    if str(genesis_path) not in sys.path:
        sys.path.insert(0, str(genesis_path))

    from refactoring_engine import RefactoringEngine


class TestLogicSurgery(unittest.TestCase):
    def setUp(self):
        self.engine = RefactoringEngine()
        self.mock_gateway = MagicMock()

    @patch("cognitive_gateway.Gateway")
    def test_perform_surgery_logic_compression(self, mock_gateway):
        """测试逻辑手术：深度压缩与重构"""
        mock_gateway.call.return_value = {"status": "success", "content": "class CleanOrgan: pass"}

        legacy_code = "class MessyOrgan: def old(self): pass; def old2(self): pass"
        result = self.engine.perform_surgery(legacy_code, gateway=mock_gateway)

        self.assertIn("class CleanOrgan", result)
        mock_gateway.call.assert_called()
        # 验证 prompt 中包含了手术公理
        args, _ = mock_gateway.call.call_args
        self.assertIn("LOGIC_SURGERY_AXIOM", args[0])


if __name__ == "__main__":
    unittest.main()
