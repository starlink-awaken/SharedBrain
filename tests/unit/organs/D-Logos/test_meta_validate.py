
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
Summary: 'Auto-generated metadata for test_meta_validate.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Meta Validate ≡ Test
# 内涵 ≝ {Test, Meta, Validate}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestMetaValidate)}
# 功能 ⊢ {Test_Meta, Meta_Validate, Validate_Init}
# =============================================================================


"""元验证引擎测试"""

import logging
import sys
from pathlib import Path
from unittest import TestCase

_log = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from organs.D_Logos.organs.meta_validate import (
    ConfidenceScore,
    GroundTruth,
    MetaValidateEngine,
    ValidationStatus,
)


class TestMetaValidate(TestCase):
    """元验证引擎测试"""

    def test_benchmark_tiny(self):
        """测试tiny基准测试"""
        engine = MetaValidateEngine()
        result = engine.run_benchmark("tiny")

        self.assertEqual(result.suite_name, "tiny")
        self.assertEqual(result.total_tests, 10)
        self.assertGreaterEqual(result.pass_rate, 0.0)
        self.assertLessEqual(result.pass_rate, 1.0)

    def test_benchmark_small(self):
        """测试small基准测试"""
        engine = MetaValidateEngine()
        result = engine.run_benchmark("small")

        self.assertEqual(result.suite_name, "small")
        self.assertEqual(result.total_tests, 20)

    def test_confidence_calculation(self):
        """测试置信度计算"""
        engine = MetaValidateEngine()
        confidence = engine._calculate_confidence(
            syntax_valid=True,
            logic_valid=True,
            semantic_valid=True,
            fp_count=0,
            fn_count=0,
        )

        self.assertIsInstance(confidence, ConfidenceScore)
        self.assertGreaterEqual(confidence.score, 0.0)
        self.assertLessEqual(confidence.score, 1.0)
        self.assertGreaterEqual(confidence.precision, 0.0)
        self.assertGreaterEqual(confidence.recall, 0.0)
        self.assertGreaterEqual(confidence.f1_score, 0.0)

    def test_confidence_with_errors(self):
        """测试带错误的置信度计算"""
        engine = MetaValidateEngine()
        confidence = engine._calculate_confidence(
            syntax_valid=True,
            logic_valid=True,
            semantic_valid=False,
            fp_count=2,
            fn_count=3,
        )

        self.assertLess(confidence.score, 1.0)

    def test_syntax_verify(self):
        """测试语法验证"""
        engine = MetaValidateEngine()

        class MockReport:
            total_declarations = 10
            total_entities = 15
            matched_count = 8

        valid, errors = engine._verify_syntax(MockReport())
        self.assertTrue(valid)
        self.assertEqual(len(errors), 0)

    def test_syntax_verify_missing_fields(self):
        """测试缺少字段的语法验证"""
        engine = MetaValidateEngine()

        class MockReport:
            total_declarations = 10
            # 缺少 total_entities 和 matched_count

        valid, errors = engine._verify_syntax(MockReport())
        self.assertFalse(valid)
        self.assertGreater(len(errors), 0)

    def test_logic_verify(self):
        """测试逻辑验证"""
        engine = MetaValidateEngine()

        class MockReport:
            total_declarations = 10
            matched_count = 8
            unmatched_doc_count = 2

        valid, errors = engine._verify_logic(MockReport())
        self.assertTrue(valid)
        self.assertEqual(len(errors), 0)

    def test_logic_verify_invalid(self):
        """测试无效的逻辑验证"""
        engine = MetaValidateEngine()

        class MockReport:
            total_declarations = 10
            matched_count = 8
            unmatched_doc_count = 5  # 8 + 5 > 10

        valid, errors = engine._verify_logic(MockReport())
        self.assertFalse(valid)
        self.assertGreater(len(errors), 0)

    def test_false_positive_detection(self):
        """测试误报检测"""
        engine = MetaValidateEngine()

        class MockIssue:
            description = "deprecated API"

        self.assertTrue(engine._is_likely_false_positive(MockIssue()))

    def test_false_negative_detection(self):
        """测试漏报检测"""
        engine = MetaValidateEngine()

        entity = {"name": "public_api", "id": "api-1"}
        self.assertTrue(engine._is_likely_false_negative(entity))

    def test_semantic_verify(self):
        """测试语义验证"""
        engine = MetaValidateEngine()

        class MockReport:
            issues = []

        gt = GroundTruth.create_from_audit(
            project="test",
            version="1.0",
            files={},
            expected_alignment={"issues": []},
        )

        valid, fps, fns = engine._verify_semantic(MockReport(), gt)
        self.assertTrue(valid)
        self.assertEqual(len(fps), 0)
        self.assertEqual(len(fns), 0)

    def test_verify_alignment_result(self):
        """测试验证对齐结果"""
        engine = MetaValidateEngine()

        class MockReport:
            id = "test-report"
            total_declarations = 10
            total_entities = 15
            matched_count = 8
            issues = []

        result = engine.verify_alignment_result(MockReport())

        self.assertIsNotNone(result)
        self.assertIsNotNone(result.confidence)
        self.assertIn(
            result.status,
            [
                ValidationStatus.VALID,
                ValidationStatus.PARTIAL,
                ValidationStatus.INVALID,
            ],
        )


if __name__ == "__main__":
    import unittest

    unittest.main()
