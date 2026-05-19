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
# Test Fractal Engine ≡ Test
# 内涵 ≝ {Test, Fractal, Engine}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFractalEngine)}
# 功能 ⊢ {Test_Fractal, Fractal_Engine, Engine_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

from nucleus.Z_Microkernel.organs.fractal_engine import (
    FractalEngine,
    FractalPattern,
    FractalScale,
    ReplicationResult,
)


class TestRegister:
    def test_register_pattern(self):
        fe = FractalEngine()
        pat = fe.register_pattern("observer", {"on_event": "handle"})
        assert pat.name == "observer"
        assert pat.scale == FractalScale.MESO

    def test_get_pattern(self):
        fe = FractalEngine()
        pat = fe.register_pattern("singleton", {"max": 1})
        fetched = fe.get_pattern(pat.pattern_id)
        assert fetched is pat

    def test_get_nonexistent(self):
        fe = FractalEngine()
        assert fe.get_pattern("nope") is None


class TestReplicate:
    def test_replicate_at_scale(self):
        fe = FractalEngine()
        src = fe.register_pattern("reactor", {"loop": True}, FractalScale.MICRO)
        result = fe.replicate(src.pattern_id, FractalScale.MACRO)
        assert result.success is True
        assert result.target_scale == "macro"
        child = fe.get_pattern(result.new_pattern_id)
        assert child.depth == 1

    def test_replicate_with_adaptations(self):
        fe = FractalEngine()
        src = fe.register_pattern("base", {"timeout": 10})
        result = fe.replicate(src.pattern_id, FractalScale.META, {"timeout": 60})
        child = fe.get_pattern(result.new_pattern_id)
        assert child.template["timeout"] == 60

    def test_max_depth(self):
        fe = FractalEngine()
        fe.MAX_REPLICATION_DEPTH = 1
        src = fe.register_pattern("a", {})
        r1 = fe.replicate(src.pattern_id, FractalScale.MACRO)
        r2 = fe.replicate(r1.new_pattern_id, FractalScale.META)
        assert r2.success is False

    def test_replicate_unknown_source(self):
        fe = FractalEngine()
        result = fe.replicate("nope", FractalScale.MICRO)
        assert result.success is False


class TestScaleTransform:
    def test_scale_up(self):
        fe = FractalEngine()
        src = fe.register_pattern("x", {}, FractalScale.MICRO)
        result = fe.scale_transform(src.pattern_id, "up")
        assert result.success is True
        child = fe.get_pattern(result.new_pattern_id)
        assert child.scale == FractalScale.MESO

    def test_scale_down(self):
        fe = FractalEngine()
        src = fe.register_pattern("x", {}, FractalScale.MESO)
        result = fe.scale_transform(src.pattern_id, "down")
        assert result.success is True
        child = fe.get_pattern(result.new_pattern_id)
        assert child.scale == FractalScale.MICRO

    def test_scale_up_at_max(self):
        fe = FractalEngine()
        src = fe.register_pattern("x", {}, FractalScale.META)
        result = fe.scale_transform(src.pattern_id, "up")
        assert result.success is False

    def test_scale_down_at_min(self):
        fe = FractalEngine()
        src = fe.register_pattern("x", {}, FractalScale.MICRO)
        result = fe.scale_transform(src.pattern_id, "down")
        assert result.success is False


class TestLineage:
    def test_lineage_chain(self):
        fe = FractalEngine()
        p1 = fe.register_pattern("root", {})
        r1 = fe.replicate(p1.pattern_id, FractalScale.MACRO)
        r2 = fe.replicate(r1.new_pattern_id, FractalScale.META)
        lineage = fe.get_lineage(r2.new_pattern_id)
        assert len(lineage) == 3
        assert lineage[0] == p1.pattern_id

    def test_descendants(self):
        fe = FractalEngine()
        p1 = fe.register_pattern("root", {})
        r1 = fe.replicate(p1.pattern_id, FractalScale.MACRO)
        fe.replicate(p1.pattern_id, FractalScale.MICRO)
        fe.replicate(r1.new_pattern_id, FractalScale.META)
        desc = fe.get_descendants(p1.pattern_id)
        assert len(desc) == 3


class TestCountAndList:
    def test_count_by_scale(self):
        fe = FractalEngine()
        fe.register_pattern("a", {}, FractalScale.MICRO)
        fe.register_pattern("b", {}, FractalScale.MICRO)
        fe.register_pattern("c", {}, FractalScale.MACRO)
        counts = fe.count_by_scale()
        assert counts["micro"] == 2
        assert counts["macro"] == 1

    def test_list_patterns(self):
        fe = FractalEngine()
        fe.register_pattern("a", {})
        fe.register_pattern("b", {})
        assert len(fe.list_patterns()) == 2


class TestDataclasses:
    def test_replication_result_defaults(self):
        r = ReplicationResult(success=True)
        assert r.new_pattern_id == ""
        assert r.errors == []

    def test_fractal_pattern_defaults(self):
        fp = FractalPattern(pattern_id="x", name="y", template={})
        assert fp.scale == FractalScale.MESO
        assert fp.depth == 0
