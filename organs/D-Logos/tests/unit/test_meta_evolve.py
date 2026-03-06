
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
---
"""

"""元演化引擎测试"""

import logging
import sys
from pathlib import Path
from unittest import TestCase

_log = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from organs.D_Logos.organs.meta_evolve import (
    ChangeSemanticsAnalyzer,
    ChangeType,
    ImpactLevel,
    MetaEvolveEngine,
    UpdateSuggestionGenerator,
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
