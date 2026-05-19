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
# Test Knowledge Archetype Bridge ≡ Test
# 内涵 ≝ {Test, Knowledge, Archetype, Bridge}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestKnowledgeArchetypeBridge)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Archetype, Archetype_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: unit-test
# status: active
# ---

from unittest.mock import MagicMock, patch

import pytest


def _make_pattern(
    key: str = "auth.login",
    data: dict | None = None,
    confidence: float = 0.9,
    count: int = 5,
) -> dict:
    """Helper to build a pattern dict matching KnowledgeDistiller output."""
    return {
        "id": f"sha256-{key}",
        "pattern_key": key,
        "data": data or {"token": key, "value": 42},
        "metadata": {"confidence": confidence, "count": count},
        "created_at": 1700000000.0,
        "updated_at": 1700000000.0,
    }


@pytest.fixture()
def _patch_base_membrane():
    """Neuter BaseMembrane so tests don't need the full microkernel."""
    with patch(
        "organs.D_Genesis.organs.knowledge_archetype_bridge.BaseMembrane",
        new=MagicMock,
    ):
        yield


@pytest.fixture()
def bridge(_patch_base_membrane):
    """Instantiate the bridge with mocked dependencies."""
    from organs.D_Genesis.organs.knowledge_archetype_bridge import (
        KnowledgeArchetypeBridge,
    )

    b = KnowledgeArchetypeBridge.__new__(KnowledgeArchetypeBridge)
    b._distiller = MagicMock()
    b._extractor = MagicMock()
    return b


# ------------------------------------------------------------------
# 1. distill_from_knowledge — success path
# ------------------------------------------------------------------


class TestDistillFromKnowledgeSuccess:
    def test_success(self, bridge):
        patterns = [_make_pattern("auth.login", confidence=0.95)]
        bridge._distiller.recall_patterns.return_value = patterns
        bridge._extractor.distill_archetype.return_value = "def archetype(): pass"
        bridge._extractor.commit_archetype.return_value = True

        result = bridge.distill_from_knowledge("auth.login", "auth_component")

        assert result["status"] == "success"
        assert result["archetype_name"] == "auth_component"
        assert result["patterns_used"] == 1
        assert result["committed"] is True
        bridge._extractor.distill_archetype.assert_called_once()
        bridge._extractor.commit_archetype.assert_called_once_with(
            "def archetype(): pass", "auth_component"
        )


# ------------------------------------------------------------------
# 2. distill_from_knowledge — low confidence skip
# ------------------------------------------------------------------


class TestDistillSkipsLowConfidence:
    def test_skips_low_confidence(self, bridge):
        patterns = [
            _make_pattern("weak", confidence=0.3),
            _make_pattern("also_weak", confidence=0.5),
        ]
        bridge._distiller.recall_patterns.return_value = patterns

        result = bridge.distill_from_knowledge("weak", "comp", min_confidence=0.6)

        assert result["status"] == "skipped"
        assert result["patterns_used"] == 0
        assert result["committed"] is False
        bridge._extractor.distill_archetype.assert_not_called()


# ------------------------------------------------------------------
# 3. distill_from_knowledge — no patterns at all
# ------------------------------------------------------------------


class TestDistillNoPatterns:
    def test_no_patterns(self, bridge):
        bridge._distiller.recall_patterns.return_value = []

        result = bridge.distill_from_knowledge("empty_key", "comp")

        assert result["status"] == "skipped"
        assert result["patterns_used"] == 0
        assert result["committed"] is False


# ------------------------------------------------------------------
# 4. batch_distill — multiple keys
# ------------------------------------------------------------------


class TestBatchDistill:
    def test_multiple_keys(self, bridge):
        high = [_make_pattern("k1", confidence=0.8)]
        bridge._distiller.recall_patterns.side_effect = [high, []]
        bridge._extractor.distill_archetype.return_value = "code"
        bridge._extractor.commit_archetype.return_value = True

        results = bridge.batch_distill(["k1", "k2"])

        assert len(results) == 2
        assert results[0]["status"] == "success"
        assert results[1]["status"] == "skipped"


# ------------------------------------------------------------------
# 5. _patterns_to_code_samples — format verification
# ------------------------------------------------------------------


class TestPatternsToCodeSamples:
    def test_format(self, bridge):
        patterns = [
            _make_pattern("db.query", data={"sql": "SELECT 1"}, confidence=0.9, count=7),
        ]

        samples = bridge._patterns_to_code_samples(patterns)

        assert len(samples) == 1
        code = samples[0]
        assert "# Pattern: db.query" in code
        assert "# Frequency: 7, Confidence: 0.9" in code
        assert "PATTERN_DB_QUERY" in code
        assert "def apply_db_query(context: dict) -> dict:" in code
        assert '"sql": "SELECT 1"' in code


# ------------------------------------------------------------------
# 6. distill handles import error (D-Excretion unavailable)
# ------------------------------------------------------------------


class TestDistillHandlesImportError:
    def test_import_error(self, bridge):
        bridge._distiller = None

        with patch(
            "organs.D_Genesis.organs.knowledge_archetype_bridge._knowledge_distiller_mod",
            side_effect=ImportError("D-Excretion not installed"),
        ):
            result = bridge.distill_from_knowledge("any", "comp")

        assert result["status"] == "error"
        assert result["patterns_used"] == 0
        assert result["committed"] is False

    def test_extractor_import_error(self, bridge):
        patterns = [_make_pattern("needs.extractor", confidence=0.95)]
        bridge._extractor = None
        bridge._distiller.recall_patterns.return_value = patterns

        real_import = __import__

        def _raise_extractor(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "organs.D_Genesis.organs.archetype_extractor":
                raise ImportError("ArchetypeExtractor unavailable")
            return real_import(name, globals, locals, fromlist, level)

        with patch("builtins.__import__", side_effect=_raise_extractor):
            result = bridge.distill_from_knowledge("needs.extractor", "comp")

        assert result["status"] == "error"
        assert result["patterns_used"] == 1
        assert result["committed"] is False


class TestKnowledgeDistillerLoaderFallback:
    def test_loader_oserror_returns_none(self):
        from organs.D_Genesis.organs import knowledge_archetype_bridge as bridge_mod

        with patch.object(
            bridge_mod.importlib,
            "import_module",
            side_effect=OSError("knowledge distiller loader failed"),
        ):
            assert bridge_mod._knowledge_distiller_mod() is None


# ------------------------------------------------------------------
# 7. distill handles extraction failure (error stub)
# ------------------------------------------------------------------


class TestDistillHandlesExtractionFailure:
    def test_error_stub(self, bridge):
        patterns = [_make_pattern("k", confidence=0.99)]
        bridge._distiller.recall_patterns.return_value = patterns
        bridge._extractor.distill_archetype.return_value = (
            "# [!] Gateway unavailable for distillation"
        )

        result = bridge.distill_from_knowledge("k", "comp")

        assert result["status"] == "error"
        assert result["patterns_used"] == 1
        assert result["committed"] is False
        bridge._extractor.commit_archetype.assert_not_called()
