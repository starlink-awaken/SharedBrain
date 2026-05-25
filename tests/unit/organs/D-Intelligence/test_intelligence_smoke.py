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
# Test Intelligence Smoke ≡ Test
# 内涵 ≝ {Test, Intelligence, Smoke}
# 外延 ≝ {e | e ∈ D-Intelligence ∧ implements(e, TestIntelligenceSmoke)}
# 功能 ⊢ {Test_Intelligence, Intelligence_Smoke, Smoke_Init}
# =============================================================================

"""Smoke tests for D-Intelligence domain."""


class TestIntentClassifier:
    def test_complexity_level_enum(self):
        from organs.D_Intelligence.organs.intent_classifier import ComplexityLevel

        assert len(list(ComplexityLevel)) >= 2
        assert ComplexityLevel.SIMPLE.value == "SIMPLE"
        assert ComplexityLevel.COMPLEX.value == "COMPLEX"

    def test_classification_result_creation(self):
        from organs.D_Intelligence.organs.intent_classifier import (
            ClassificationResult,
            ComplexityLevel,
        )

        result = ClassificationResult(
            level=ComplexityLevel.SIMPLE,
            confidence=0.9,
            rationale="test",
            suggested_swarm_size=1,
        )
        assert result.level == ComplexityLevel.SIMPLE
        assert result.confidence == 0.9
        assert result.suggested_swarm_size == 1

    def test_classifier_construction(self):
        from organs.D_Intelligence.organs.intent_classifier import IntentClassifier

        clf = IntentClassifier(llm_enhance=False)
        assert clf is not None


class TestPerceptionManager:
    def test_importable(self):
        from organs.D_Intelligence.organs.perception_manager import PerceptionManager

        assert PerceptionManager is not None

    def test_construction(self, tmp_path):
        from organs.D_Intelligence.organs.perception_manager import PerceptionManager

        mgr = PerceptionManager(db_path=str(tmp_path / "perception.db"))
        assert mgr is not None

    def test_construction_creates_missing_parent_directory(self, tmp_path):
        from organs.D_Intelligence.organs.perception_manager import PerceptionManager

        db_path = tmp_path / "nested" / "perception.db"
        mgr = PerceptionManager(db_path=str(db_path))

        assert mgr is not None
        assert db_path.parent.is_dir()


class TestSemanticMatcher:
    def test_importable(self):
        from organs.D_Intelligence.organs.semantic_matcher import SemanticMatcher

        assert SemanticMatcher is not None

    def test_role_match_result_creation(self):
        from organs.D_Intelligence.organs.semantic_matcher import RoleMatchResult

        r = RoleMatchResult(
            role_id="r1",
            match_mode="exact",
            total_score=0.95,
            confidence=0.9,
            matched_materials=[],
        )
        assert r.role_id == "r1"
        assert r.total_score == 0.95

    def test_construction(self):
        from organs.D_Intelligence.organs.semantic_matcher import SemanticMatcher

        sm = SemanticMatcher()
        assert sm is not None
