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
# Test Meta Validate Coverage ≡ Test
# 内涵 ≝ {Test, Meta, Validate, Coverage}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestMetaValidateCoverage)}
# 功能 ⊢ {Test_Meta, Meta_Validate, Validate_Init}
# =============================================================================

# ---
# domain: D-Logos
# layer: test
# status: active
# ---

"""Comprehensive tests for D-Logos meta_validate mixin classes and doc_type_validator."""

import json
from pathlib import Path
from unittest.mock import MagicMock

from organs.D_Logos.organs.meta_validate_types import ConfidenceScore, GroundTruth


class _MockReport:
    """Helper mock for meta_validate tests."""

    def __init__(self, **kwargs):
        defaults = {
            "total_declarations": 10,
            "total_entities": 8,
            "matched_count": 7,
            "unmatched_doc_count": 2,
            "precision": 0.85,
            "recall": 0.80,
            "f1_score": 0.82,
            "validation_time": 1.0,
            "issues": [],
        }
        defaults.update(kwargs)
        for key, value in defaults.items():
            setattr(self, key, value)


def _make_ground_truth(
    expected_alignment: dict | None = None,
    *,
    gt_id: str = "gt-001",
) -> GroundTruth:
    return GroundTruth(
        id=gt_id,
        project="D-Logos",
        version="1.0.0",
        timestamp=0.0,
        files={"organs/D-Logos/organs/meta_validate.py": "MetaValidateEngine"},
        expected_alignment=expected_alignment or {"issues": []},
        source="unit-test",
    )


class TestMetaVerifyMixin:
    def _make_mixin(self):
        from organs.D_Logos.organs.meta_validate_verify import _MetaVerifyMixin

        class TestImpl(_MetaVerifyMixin):
            pass

        return TestImpl()

    def test_verify_syntax_ok(self):
        mixin = self._make_mixin()
        report = _MockReport()
        ok, errs = mixin._verify_syntax(report)
        assert ok is True
        assert errs == []

    def test_verify_syntax_missing_fields(self):
        mixin = self._make_mixin()
        report = MagicMock(spec=[])  # No attributes
        ok, errs = mixin._verify_syntax(report)
        assert ok is False
        assert len(errs) == 3

    def test_verify_syntax_partial_fields(self):
        mixin = self._make_mixin()

        class PartialReport:
            total_entities = 8
            matched_count = 7

        ok, errs = mixin._verify_syntax(PartialReport())

        assert ok is False
        assert any("total_declarations" in err for err in errs)

    def test_verify_logic_ok(self):
        mixin = self._make_mixin()
        report = _MockReport()
        ok, errs = mixin._verify_logic(report)
        assert ok is True
        assert errs == []

    def test_verify_logic_inconsistent(self):
        mixin = self._make_mixin()
        report = _MockReport(total_declarations=5, matched_count=4, unmatched_doc_count=4)
        ok, errs = mixin._verify_logic(report)
        assert ok is False
        assert errs == ["逻辑错误: matched + unmatched > total"]

    def test_verify_semantic(self):
        mixin = self._make_mixin()
        issue = MagicMock()
        issue.declaration_name = "alpha"
        issue.id = "issue-001"
        report = _MockReport(issues=[issue])
        ground_truth = _make_ground_truth(
            {"issues": [{"declaration_name": "alpha", "description": "matched"}]}
        )

        ok, false_positives, false_negatives = mixin._verify_semantic(report, ground_truth)

        assert ok is True
        assert false_positives == []
        assert false_negatives == []

    def test_calculate_confidence(self):
        mixin = self._make_mixin()
        confidence = mixin._calculate_confidence(True, True, True, 1, 0)

        assert isinstance(confidence, ConfidenceScore)
        assert 0.0 <= confidence.score <= 1.0
        assert confidence.precision < 1.0
        assert confidence.recall == 1.0

    def test_is_likely_false_positive_true(self):
        mixin = self._make_mixin()
        issue = MagicMock()
        issue.description = "deprecated optional field"
        assert mixin._is_likely_false_positive(issue) is True

    def test_is_likely_false_positive_false(self):
        mixin = self._make_mixin()
        issue = MagicMock()
        issue.description = "required schema mismatch"
        assert mixin._is_likely_false_positive(issue) is False

    def test_is_likely_false_negative_true(self):
        mixin = self._make_mixin()
        entity = {"name": "public_api", "type": "function"}
        assert mixin._is_likely_false_negative(entity) is True

    def test_is_likely_false_negative_false(self):
        mixin = self._make_mixin()
        entity = {"name": "internal_helper", "type": "function"}
        assert mixin._is_likely_false_negative(entity) is False

    def test_calculate_confidence_full(self):
        mixin = self._make_mixin()
        report = _MockReport(issues=[MagicMock()], total_declarations=10, matched_count=8)

        confidence = mixin.calculate_confidence(report)

        assert isinstance(confidence, ConfidenceScore)
        assert 0.0 <= confidence.score <= 1.0
        assert {"precision", "recall", "benchmark"} <= set(confidence.factors)


class TestMetaBenchmarkMixin:
    def _make_mixin(self):
        from organs.D_Logos.organs.meta_validate_benchmark import _MetaBenchmarkMixin

        class TestImpl(_MetaBenchmarkMixin):
            def _verify_syntax(self, report):
                return True, []

            def _verify_logic(self, report):
                return True, []

            def _verify_semantic(self, report, ground_truth=None):
                return True, [], []

            def _is_likely_false_positive(self, issue):
                return "deprecated" in getattr(issue, "description", "")

            def _is_likely_false_negative(self, entity):
                return "api" in entity.get("name", "")

            def _calculate_confidence(self, *args, **kwargs):
                return ConfidenceScore(
                    score=0.9,
                    precision=0.9,
                    recall=0.9,
                    f1_score=0.9,
                    benchmark_pass_rate=0.9,
                    factors={"test": 1.0},
                )

            def verify_alignment_result(self):
                return True

            def _save_ground_truths(self):
                return None

            def _load_ground_truths(self):
                return None

            def _save_validation_history(self):
                return None

        return TestImpl()

    def test_import(self):
        from organs.D_Logos.organs.meta_validate_benchmark import _MetaBenchmarkMixin

        assert _MetaBenchmarkMixin is not None

    def test_test_syntax_required_fields(self):
        mixin = self._make_mixin()
        assert mixin._test_syntax_required_fields() is True

    def test_confidence_calc_helper(self):
        mixin = self._make_mixin()
        assert mixin._test_confidence_calc() is True

    def test_benchmark_methods_exist(self):
        mixin = self._make_mixin()
        methods = [getattr(mixin, name) for name in dir(mixin) if name.startswith("_test_")]

        assert methods
        for method in methods:
            result = method()
            assert isinstance(result, bool)


class TestMetaPersistenceMixin:
    def _make_mixin(self, data_dir: Path):
        from organs.D_Logos.organs.meta_validate_persist import _MetaPersistenceMixin

        class TestImpl(_MetaPersistenceMixin):
            def __init__(self, data_dir: Path):
                self.data_dir = data_dir
                self.ground_truths: dict[str, GroundTruth] = {}
                self.validation_history = []

        return TestImpl(data_dir)

    def test_import(self):
        from organs.D_Logos.organs.meta_validate_persist import _MetaPersistenceMixin

        assert _MetaPersistenceMixin is not None

    def test_load_ground_truths_no_file(self, tmp_path: Path):
        mixin = self._make_mixin(tmp_path)
        mixin._load_ground_truths()
        assert mixin.ground_truths == {}

    def test_load_ground_truth_from_file(self, tmp_path: Path):
        mixin = self._make_mixin(tmp_path)
        ground_truth_file = tmp_path / "annotations.json"
        ground_truth_file.write_text(
            json.dumps(
                {
                    "id": "GT",
                    "project": "D-Logos",
                    "version": "1.0.0",
                    "timestamp": 1.0,
                    "source": "human_audit",
                    "annotations": [
                        {
                            "module": "organs.D_Logos.organs.meta_validate",
                            "api_name": "verify_alignment_result",
                            "signature": "(report)",
                            "description": "Validate an alignment report",
                            "expected_behavior": {"returns": "ValidationVerification"},
                            "validation_criteria": {"status": "valid"},
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )

        loaded = mixin.load_ground_truth_from_file(ground_truth_file)

        assert loaded == 1
        assert len(mixin.ground_truths) == 1

    def test_validate_against_ground_truth_empty(self, tmp_path: Path):
        mixin = self._make_mixin(tmp_path)
        result = mixin.validate_against_ground_truth()
        assert result == {"total": 0, "passed": 0, "failed": 0, "details": [], "accuracy": 0.0}

    def test_add_ground_truth(self, tmp_path: Path):
        mixin = self._make_mixin(tmp_path)
        ground_truth = _make_ground_truth(
            {
                "api_name": "validate_alignment",
                "signature": "(report)",
                "description": "Validate the report",
            },
            gt_id="test_gt_1",
        )

        mixin.add_ground_truth(ground_truth)

        assert "test_gt_1" in mixin.ground_truths
        saved = json.loads((tmp_path / "ground_truths.json").read_text(encoding="utf-8"))
        assert saved["ground_truths"][0]["id"] == "test_gt_1"

    def test_save_ground_truths(self, tmp_path: Path):
        mixin = self._make_mixin(tmp_path)
        mixin.ground_truths["test_gt_2"] = _make_ground_truth(
            {
                "api_name": "validate_alignment",
                "signature": "(report)",
                "description": "Validate the report",
            },
            gt_id="test_gt_2",
        )

        mixin._save_ground_truths()

        saved = json.loads((tmp_path / "ground_truths.json").read_text(encoding="utf-8"))
        assert saved["ground_truths"][0]["id"] == "test_gt_2"


class TestDocTypeValidator:
    def _make_validator(self):
        from organs.D_Logos.organs.doc_type_validator import DocTypeValidator

        return DocTypeValidator()

    def test_import(self):
        from organs.D_Logos.organs.doc_type_validator import DocTypeValidator

        assert DocTypeValidator is not None

    def test_instantiation(self):
        validator = self._make_validator()
        assert validator is not None

    def test_validate_frontmatter_valid(self):
        validator = self._make_validator()
        content = (
            "---\n"
            "Type: State\n"
            "Status: ACTIVE\n"
            "Layer: L2\n"
            "Summary: System overview\n"
            "Updated: 2026-03-22\n"
            "---\n"
            "# Doc content"
        )

        issues = validator.validate_frontmatter(Path("docs/20-architecture/20-system.md"), content)

        assert issues == []

    def test_validate_frontmatter_missing(self):
        validator = self._make_validator()
        issues = validator.validate_frontmatter(
            Path("docs/20-architecture/20-system.md"),
            "# Just a plain document with no frontmatter",
        )

        assert len(issues) == len(validator.REQUIRED_FRONTMATTER)

    def test_validate_filename_valid(self):
        validator = self._make_validator()
        issues = validator.validate_filename(Path("docs/20-architecture/20-system.md"))
        assert issues == []

    def test_validate_placement_valid(self):
        validator = self._make_validator()
        issues = validator.validate_placement(
            Path("docs/20-architecture/20-system.md"),
            "State",
        )
        assert issues == []

    def test_validate_placement_wrong_location(self):
        validator = self._make_validator()
        issues = validator.validate_placement(
            Path("docs/30-user-guides/30-guide.md"),
            "State",
        )

        assert len(issues) == 1
        assert "mismatch" in issues[0].message

    def test_extract_frontmatter_valid(self):
        validator = self._make_validator()
        content = "---\nType: State\nStatus: ACTIVE\nUpdated: 2026-03-22\n---\nContent"

        result = validator._extract_frontmatter(content)

        assert result == {"Type": "State", "Status": "ACTIVE", "Updated": "2026-03-22"}

    def test_extract_frontmatter_empty(self):
        validator = self._make_validator()
        assert validator._extract_frontmatter("No frontmatter here") is None
