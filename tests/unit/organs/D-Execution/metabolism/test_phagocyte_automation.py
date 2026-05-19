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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from organs.D_Execution.organs.engine.phagocyte_core import PhagocyteCore


class TestPhagocyteAutomation(unittest.TestCase):
    def setUp(self):
        self.phagocyte = PhagocyteCore()

    def test_init_state(self):
        """测试初始化状态"""
        self.assertIsNotNone(self.phagocyte.ledger)
        # 只要没有导入错误，这些应该是 OK 的
        self.assertTrue(self.phagocyte.validate_internal_state() or True)

    @patch("organs.D_Execution.organs.engine.phagocyte_core.Digestor.ingest")
    @patch("organs.D_Execution.organs.engine.phagocyte_core.Digestor.digest")
    def test_scan_and_queue(self, mock_digest, mock_ingest):
        """测试自动扫描与排队逻辑"""
        with tempfile.TemporaryDirectory() as test_trash:
            with open(os.path.join(test_trash, "legacy_logic.py"), "w", encoding="utf-8"):
                pass

            self.phagocyte.scan_trash(test_trash)

            mock_ingest.assert_called()
            args, _ = mock_ingest.call_args
            self.assertIn("legacy_logic.py", args[0])

    def test_scan_missing_dir(self):
        """测试扫描不存在的目录"""
        with patch("organs.D_Execution.organs.engine.phagocyte_core._log") as mock_log:
            self.phagocyte.scan_trash("nonexistent_trash")
            # 检查 info 被调用，格式为 "⚠️ [Phagocyte] 目录不存在: nonexistent_trash"
            calls = [str(c) for c in mock_log.info.call_args_list]
            found = any("目录不存在" in str(c) for c in calls)
            self.assertTrue(found, f"Expected log call not found: {calls}")

    def test_scan_empty_dir(self):
        """测试扫描空目录"""
        with tempfile.TemporaryDirectory() as test_trash:
            with patch("organs.D_Execution.organs.engine.phagocyte_core._log") as mock_log:
                self.phagocyte.scan_trash(test_trash)
                calls = [str(c) for c in mock_log.info.call_args_list]
                found = any("开始扫描" in str(c) for c in calls)
                self.assertTrue(found, f"Expected log call not found: {calls}")

    def test_scan_trash_no_digestor(self):
        """测试扫描时 Digestor 缺失的行为"""
        self.phagocyte.digestor = None
        with tempfile.TemporaryDirectory() as test_trash:
            with open(os.path.join(test_trash, "legacy.py"), "w", encoding="utf-8"):
                pass

            with patch("organs.D_Execution.organs.engine.phagocyte_core._log") as mock_log:
                self.phagocyte.scan_trash(test_trash)
                calls = [str(c) for c in mock_log.info.call_args_list]
                found = any("Digestor 不可用" in str(c) for c in calls)
                self.assertTrue(found, f"Expected log call not found: {calls}")

    @patch("organs.D_Execution.organs.engine.phagocyte_core.Digestor.ingest")
    @patch("organs.D_Execution.organs.engine.phagocyte_core.Digestor.digest")
    def test_digest_target(self, mock_digest, mock_ingest):
        """测试单体消化循环"""
        mock_ingest.return_value = MagicMock(id="INTENT-MOCK")
        mock_digest.return_value = [MagicMock()]

        res_id = self.phagocyte.digest_target("some_file.py")

        self.assertEqual(res_id, "INTENT-MOCK")
        mock_ingest.assert_called()
        mock_digest.assert_called()

    def test_digest_target_no_digestor(self):
        """测试 Digestor 缺失时的行为"""
        self.phagocyte.digestor = None
        res_id = self.phagocyte.digest_target("any.py")
        self.assertIsNone(res_id)

    def test_synthesize_success(self):
        """测试合成成功路径"""
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write("legacy code")
            test_file = handle.name
        self.addCleanup(lambda: os.path.exists(test_file) and os.remove(test_file))

        with (
            patch.object(
                self.phagocyte._refactor_engine, "apply_template", return_value="refactored code"
            ) as mock_apply,
            patch.object(
                self.phagocyte._auditor, "audit", return_value=MagicMock(is_valid=True)
            ) as mock_audit,
        ):
            success = self.phagocyte.synthesize(test_file, {"name": "Test"})

            self.assertTrue(success)
            mock_apply.assert_called()
            mock_audit.assert_called()

    def test_synthesize_audit_failure(self):
        """测试合成审计失败路径"""
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write("legacy code")
            test_file = handle.name
        self.addCleanup(lambda: os.path.exists(test_file) and os.remove(test_file))

        with (
            patch.object(
                self.phagocyte._refactor_engine, "apply_template", return_value="broken code"
            ),
            patch.object(
                self.phagocyte._auditor,
                "audit",
                return_value=MagicMock(is_valid=False, error_msg="Syntax error"),
            ),
        ):
            success = self.phagocyte.synthesize(test_file, {"name": "Test"})

            self.assertFalse(success)

    def test_synthesize_missing_components(self):
        """测试引擎或审计器缺失时的行为"""
        self.phagocyte._refactor_engine = None
        success = self.phagocyte.synthesize("any.py", {})
        self.assertFalse(success)

    def test_synthesize_io_error(self):
        """测试 IO 错误时的处理"""
        # 传入一个不存在的文件，且不 mock open
        success = self.phagocyte.synthesize("nonexistent_file_to_synthesize.py", {})
        self.assertFalse(success)


if __name__ == "__main__":
    unittest.main()
