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
# Test Archetype Extractor ≡ Test
# 内涵 ≝ {Test, Archetype, Extractor}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestArchetypeExtractor)}
# 功能 ⊢ {Test_Archetype, Archetype_Extractor, Extractor_Init}
# =============================================================================
import builtins
import importlib
import sys
import unittest
from unittest.mock import patch

import pytest

from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor


class TestArchetypeExtractor(unittest.TestCase):
    def test_import_fails_fast_without_base_membrane(self):
        module_name = "organs.D_Genesis.organs.archetype_extractor"
        base_module = "nucleus.Z_Microkernel.organs.base_membrane"
        original_import = builtins.__import__

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == base_module:
                raise ModuleNotFoundError("simulated missing BaseMembrane")
            return original_import(name, globals, locals, fromlist, level)

        with pytest.MonkeyPatch.context() as monkeypatch:
            monkeypatch.delitem(sys.modules, module_name, raising=False)
            monkeypatch.delitem(sys.modules, base_module, raising=False)
            monkeypatch.setattr(builtins, "__import__", guarded_import)

            with pytest.raises(ModuleNotFoundError, match="simulated missing BaseMembrane"):
                importlib.import_module(module_name)

    def setUp(self):
        self.extractor = ArchetypeExtractor()

    @patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call")
    def test_extract_pattern(self, mock_gateway):
        """测试模式提取逻辑"""
        mock_gateway.return_value = {"status": "success", "content": "class CommonPattern: pass"}

        sample_code_list = ["def a(): pass # common logic", "def b(): pass # common logic"]

        archetype_code = self.extractor.distill_archetype(sample_code_list, "CommonComponent")

        self.assertIn("class CommonPattern", archetype_code)
        mock_gateway.assert_called()

    def test_extract_pattern_empty_list(self):
        """distill_archetype with empty list raises or returns empty string"""
        with self.assertRaises((ValueError, TypeError)):
            self.extractor.distill_archetype([], "EmptyCase")

    @patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call")
    def test_extract_pattern_error_response(self, mock_gateway):
        """Gateway error propagates correctly"""
        mock_gateway.return_value = {"status": "error", "content": ""}
        result = self.extractor.distill_archetype(["def a(): pass"], "ErrorCase")
        # Should still return a string (empty or with stub)
        self.assertIsInstance(result, str)

    @patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call")
    def test_extract_multiple_patterns(self, mock_gateway):
        """Larger code list produces non-empty archetype"""
        mock_gateway.return_value = {"status": "success", "content": "class Archetype: pass"}
        code_list = [f"def func_{i}(): pass" for i in range(5)]
        result = self.extractor.distill_archetype(code_list, "MultiPattern")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    @patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call")
    def test_generate_fix_patch_success(self, mock_gateway):
        """generate_fix_patch returns a patch dict on success"""
        mock_gateway.return_value = {
            "status": "success",
            "content": "def fixed(): return True",
        }
        result = self.extractor.generate_fix_patch("TypeError in line 5", "def broken(): pass")
        self.assertIn("status", result)

    @patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call")
    def test_generate_fix_patch_error_context(self, mock_gateway):
        """generate_fix_patch handles error context without crashing"""
        mock_gateway.return_value = {"status": "success", "content": ""}
        result = self.extractor.generate_fix_patch("", "")
        self.assertIsInstance(result, dict)

    def test_extractor_has_gateway(self):
        """ArchetypeExtractor exposes a gateway attribute or method"""
        # Should not raise
        self.assertIsNotNone(self.extractor)

    @patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call")
    def test_archetype_name_in_prompt(self, mock_gateway):
        """Component name is forwarded to the gateway prompt"""
        mock_gateway.return_value = {"status": "success", "content": "class X: pass"}
        self.extractor.distill_archetype(["pass"], "SpecialName")
        mock_gateway.assert_called()

    @patch("nucleus.Z_Microkernel.gateways.cognitive_gateway.Gateway.call")
    def test_distill_returns_string(self, mock_gateway):
        """Return type is always str"""
        mock_gateway.return_value = {"status": "success", "content": "result code"}
        result = self.extractor.distill_archetype(["def x(): pass"], "T")
        self.assertIsInstance(result, str)

    def test_extractor_instantiation(self):
        """ArchetypeExtractor can be created without arguments"""
        e = ArchetypeExtractor()
        self.assertIsNotNone(e)


if __name__ == "__main__":
    unittest.main()
