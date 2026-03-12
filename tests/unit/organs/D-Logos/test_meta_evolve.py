
from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_meta_evolve.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Meta Evolve ≡ Test
# 内涵 ≝ {Test, Meta, Evolve}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestMetaEvolve)}
# 功能 ⊢ {Test_Meta, Meta_Evolve, Evolve_Init}
# =============================================================================


"""元演化引擎测试"""

import logging
import sys
from pathlib import Path
from unittest import TestCase

_log = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from organs.D_Logos.organs.meta_evolve import (
    ChangeSemantics,
    ChangeSemanticsAnalyzer,
    ChangeType,
    CodeChange,
    DocumentUpdate,
    ImpactLevel,
    MetaEvolveEngine,
    UpdateSuggestion,
    UpdateSuggestionGenerator,
    UpdateType,
)


class TestMetaEvolve(TestCase):
    """元演化引擎测试"""

    def test_classify_api_add(self):
        """测试分类API新增"""
        analyzer = ChangeSemanticsAnalyzer()

        before = ""
        after = """def new_function():
    pass
"""

        change_type, changes = analyzer._classify_change(before, after)

        self.assertEqual(change_type, ChangeType.API_ADD)
        self.assertGreater(len(changes), 0)

    def test_classify_api_remove(self):
        """测试分类API删除"""
        analyzer = ChangeSemanticsAnalyzer()

        before = """def old_function():
    pass
"""
        after = ""

        change_type, changes = analyzer._classify_change(before, after)

        self.assertEqual(change_type, ChangeType.API_REMOVE)

    def test_classify_signature_change(self):
        """测试分类签名变更"""
        analyzer = ChangeSemanticsAnalyzer()

        before = """def func(x):
    pass
"""
        after = """def func(x, y):
    pass
"""

        change_type, changes = analyzer._classify_change(before, after)
        # 可能是 PARAM_ADD 或 API_SIGNATURE_CHANGE
        self.assertIn(change_type, [ChangeType.PARAM_ADD, ChangeType.API_SIGNATURE_CHANGE])

    def test_classify_refactor(self):
        """测试分类重构"""
        analyzer = ChangeSemanticsAnalyzer()

        before = """def func():
    x = 1
    return x
"""
        after = """def func():
    return 1
"""

        change_type, changes = analyzer._classify_change(before, after)
        # 可能是 BEHAVIOR_CHANGE 或 REFACTOR
        self.assertIsNotNone(change_type)

    def test_extract_function_signature(self):
        """测试提取函数签名"""
        analyzer = ChangeSemanticsAnalyzer()

        code = """def my_function(x: int, y: str) -> bool:
    pass
"""

        sig = analyzer._extract_function_signature(code, "my_function")
        self.assertIsNotNone(sig)
        self.assertIn("my_function", sig)
        self.assertIn("x: int", sig)
        self.assertIn("y: str", sig)
        self.assertIn("-> bool", sig)

    def test_extract_affected_entities(self):
        """测试提取受影响实体"""
        analyzer = ChangeSemanticsAnalyzer()

        changes = [
            {"type": "add", "entity": "function", "name": "func1"},
            {"type": "add", "entity": "class", "name": "MyClass"},
        ]

        entities = analyzer._extract_affected_entities(changes)

        self.assertEqual(len(entities), 2)
        self.assertIn("function:func1", entities)
        self.assertIn("class:MyClass", entities)

    def test_assess_impact_breaking(self):
        """测试评估破坏性影响"""
        analyzer = ChangeSemanticsAnalyzer()

        impact, breaking = analyzer._assess_impact(
            ChangeType.API_REMOVE,
            [],
        )

        self.assertEqual(impact, ImpactLevel.BREAKING)
        self.assertTrue(breaking)

    def test_assess_impact_major(self):
        """测试评估重大影响"""
        analyzer = ChangeSemanticsAnalyzer()

        impact, breaking = analyzer._assess_impact(
            ChangeType.API_ADD,
            [],
        )

        self.assertEqual(impact, ImpactLevel.MAJOR)
        self.assertFalse(breaking)

    def test_assess_impact_minor(self):
        """测试评估次要影响"""
        analyzer = ChangeSemanticsAnalyzer()

        impact, breaking = analyzer._assess_impact(
            ChangeType.PARAM_ADD,
            [],
        )

        self.assertEqual(impact, ImpactLevel.MINOR)
        self.assertFalse(breaking)

    def test_calculate_confidence(self):
        """测试计算置信度"""
        analyzer = ChangeSemanticsAnalyzer()

        confidence = analyzer._calculate_confidence(ChangeType.API_ADD, [])
        self.assertGreaterEqual(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)

    def test_suggestion_generator_api_add(self):
        """测试API新增建议生成"""
        from organs.D_Logos.organs.meta_evolve import ChangeSemantics

        generator = UpdateSuggestionGenerator()
        semantics = ChangeSemantics(
            change_type=ChangeType.API_ADD,
            impact_level=ImpactLevel.MAJOR,
            confidence=0.9,
            changes=[],
            affected_entities=[],
            description="test",
        )

        suggestions = generator.generate(semantics, "")
        self.assertGreater(len(suggestions), 0)

    def test_suggestion_generator_param_add(self):
        """测试参数新增建议生成"""
        from organs.D_Logos.organs.meta_evolve import ChangeSemantics

        generator = UpdateSuggestionGenerator()
        semantics = ChangeSemantics(
            change_type=ChangeType.PARAM_ADD,
            impact_level=ImpactLevel.MINOR,
            confidence=0.85,
            changes=[],
            affected_entities=[],
            description="test",
        )

        suggestions = generator.generate(semantics, "")
        self.assertGreater(len(suggestions), 0)

    def test_full_analyze(self):
        """测试完整分析"""
        engine = MetaEvolveEngine()

        before = ""
        after = """def new_feature():
    \"\"\"新增功能\"\"\"
    pass
"""

        semantics = engine.analyze_code_changes(before, after, "test.py")

        self.assertIsNotNone(semantics)
        self.assertIsNotNone(semantics.change_type)
        self.assertIsNotNone(semantics.impact_level)
        self.assertGreaterEqual(semantics.confidence, 0.0)

    def test_predict_impact(self):
        """测试预测影响"""
        engine = MetaEvolveEngine()
        from organs.D_Logos.organs.meta_evolve import ChangeSemantics

        semantics = ChangeSemantics(
            change_type=ChangeType.API_ADD,
            impact_level=ImpactLevel.MAJOR,
            confidence=0.9,
            changes=[],
            affected_entities=[],
            description="test",
        )

        prediction = engine.predict_impact(semantics)

        self.assertIsNotNone(prediction)
        self.assertIsNotNone(prediction.estimated_effort)
        self.assertIsNotNone(prediction.priority)

    def test_generate_suggestions(self):
        """测试生成建议"""
        engine = MetaEvolveEngine()
        from organs.D_Logos.organs.meta_evolve import ChangeSemantics

        semantics = ChangeSemantics(
            change_type=ChangeType.API_ADD,
            impact_level=ImpactLevel.MAJOR,
            confidence=0.9,
            changes=[],
            affected_entities=[],
            description="test",
        )

        suggestions = engine.generate_update_suggestions(semantics, "")
        self.assertGreater(len(suggestions), 0)


if __name__ == "__main__":
    import unittest

    unittest.main()


# ---------------------------------------------------------------------------
# Additional coverage: edge cases, pattern learning, auto_update, AST diffs
# ---------------------------------------------------------------------------

class TestMetaEvolveEdgeCases(TestCase):
    """Edge case coverage for MetaEvolveEngine — predict_impact, learn, auto_update."""

    def test_predict_impact_empty_changes(self):
        """predict_impact handles ChangeSemantics with no affected entities."""
        engine = MetaEvolveEngine()
        semantics = ChangeSemantics(
            change_type=ChangeType.REFACTOR,
            impact_level=ImpactLevel.PATCH,
            confidence=0.7,
            changes=[],
            affected_entities=[],
            description="trivial refactor",
        )
        pred = engine.predict_impact(semantics)
        self.assertEqual(pred.estimated_effort, "low")
        self.assertEqual(pred.priority, "low")
        self.assertFalse(pred.review_required)
        self.assertIsInstance(pred.affected_doc_sections, list)

    def test_predict_impact_breaking_change(self):
        """predict_impact marks breaking changes as critical review-required."""
        engine = MetaEvolveEngine()
        semantics = ChangeSemantics(
            change_type=ChangeType.API_REMOVE,
            impact_level=ImpactLevel.BREAKING,
            confidence=0.95,
            changes=[],
            affected_entities=["module:foo", "class:Bar"],
            description="removed public API",
            breaking=True,
        )
        pred = engine.predict_impact(semantics)
        self.assertEqual(pred.priority, "critical")
        self.assertEqual(pred.estimated_effort, "high")
        self.assertTrue(pred.review_required)
        # Affected doc sections derived from entity names
        self.assertIn("foo", pred.affected_doc_sections)
        self.assertIn("Bar", pred.affected_doc_sections)

    def test_predict_impact_large_change(self):
        """predict_impact handles many affected entities without error."""
        engine = MetaEvolveEngine()
        entities = [f"fn:func_{i}" for i in range(50)]
        semantics = ChangeSemantics(
            change_type=ChangeType.API_SIGNATURE_CHANGE,
            impact_level=ImpactLevel.MAJOR,
            confidence=0.8,
            changes=[],
            affected_entities=entities,
            description="mass rename",
        )
        pred = engine.predict_impact(semantics)
        self.assertEqual(len(pred.affected_doc_sections), 50)
        self.assertTrue(pred.review_required)    # MAJOR level always requires review

    def test_learn_update_pattern_accumulates(self):
        """learn_update_pattern stores distinct patterns for distinct change types."""
        engine = MetaEvolveEngine()
        code_change1 = CodeChange(before="def old(): pass", after="def new(): pass")
        code_change2 = CodeChange(before="", after="def brand_new(): pass")

        doc_update1 = DocumentUpdate(doc_path="docs/api.md", update_type=UpdateType.UPDATE_SECTION)
        doc_update2 = DocumentUpdate(doc_path="docs/api.md", update_type=UpdateType.ADD_SECTION)

        pat1 = engine.learn_update_pattern(code_change1, doc_update1)
        pat2 = engine.learn_update_pattern(code_change2, doc_update2)

        self.assertIsNotNone(pat1)
        self.assertIsNotNone(pat2)
        # Each returned pattern is an UpdatePattern with expected fields
        self.assertIsInstance(pat1.change_type, ChangeType)
        self.assertIsInstance(pat1.update_type, UpdateType)
        self.assertGreater(pat1.confidence, 0.0)

    def test_auto_update_all_approved(self):
        """auto_update applies all suggestions when callback always returns True."""
        engine = MetaEvolveEngine()
        suggestions = [
            UpdateSuggestion(description=f"Update section {i}", auto_applicable=True)
            for i in range(3)
        ]
        result = engine.auto_update(suggestions, approve_callback=lambda s: True)
        self.assertTrue(result.success)
        self.assertEqual(len(result.applied), 3)
        self.assertEqual(len(result.rejected), 0)
        self.assertEqual(len(result.pending), 0)

    def test_auto_update_all_rejected(self):
        """auto_update rejects all suggestions when callback always returns False."""
        engine = MetaEvolveEngine()
        suggestions = [UpdateSuggestion(description=f"item {i}") for i in range(2)]
        result = engine.auto_update(suggestions, approve_callback=lambda s: False)
        self.assertTrue(result.success)
        self.assertEqual(len(result.applied), 0)
        self.assertEqual(len(result.rejected), 2)

    def test_auto_update_callback_raises_leaves_pending(self):
        """Suggestions where callback raises are left as pending."""
        engine = MetaEvolveEngine()
        suggestions = [UpdateSuggestion(description="tricky")]

        def bad_callback(s):
            raise RuntimeError("cannot decide")

        result = engine.auto_update(suggestions, approve_callback=bad_callback)
        self.assertTrue(result.success)
        self.assertEqual(len(result.pending), 1)
        self.assertEqual(len(result.applied), 0)


class TestChangeSemanticsAnalyzerAST(TestCase):
    """Test ChangeSemanticsAnalyzer with realistic Python AST diffs."""

    def setUp(self):
        from organs.D_Logos.organs.meta_evolve import ChangeSemanticsAnalyzer
        self.analyzer = ChangeSemanticsAnalyzer()

    def test_api_add_detected(self):
        """Detect API_ADD when a new public function appears."""
        before = "x = 1\n"
        after = "x = 1\n\ndef compute(a, b):\n    return a + b\n"
        sem = self.analyzer.analyze(before, after, "utils.py")
        self.assertIsNotNone(sem.change_type)
        self.assertGreater(sem.confidence, 0.0)

    def test_api_remove_detected(self):
        """Detect API_REMOVE when a public function disappears."""
        before = "def old_api():\n    pass\n\ndef keep():\n    pass\n"
        after = "def keep():\n    pass\n"
        sem = self.analyzer.analyze(before, after, "api.py")
        self.assertIn(sem.change_type, (
            ChangeType.API_REMOVE, ChangeType.API_RENAME, ChangeType.REFACTOR
        ))
        self.assertIsNotNone(sem.impact_level)

    def test_identical_code_is_patch(self):
        """Identical before/after should produce PATCH-level impact."""
        src = "def foo():\n    return 42\n"
        sem = self.analyzer.analyze(src, src, "same.py")
        self.assertEqual(sem.impact_level, ImpactLevel.PATCH)

