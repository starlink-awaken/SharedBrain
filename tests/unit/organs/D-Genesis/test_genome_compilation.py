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
# Test Genome Compilation ≡ Test
# 内涵 ≝ {Test, Genome, Compilation}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestGenomeCompilation)}
# 功能 ⊢ {Test_Genome, Genome_Compilation, Compilation_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import importlib


def _get_lc():
    mod = importlib.import_module("organs.D_Genesis.organs.life_compiler")
    lc = mod.LifeCompiler.__new__(mod.LifeCompiler)
    return lc


class TestCompileFromAxioms:
    def test_empty_axioms(self):
        lc = _get_lc()
        result = lc.compile_from_axioms([])
        assert result["status"] == "empty"

    def test_layer_axiom(self):
        lc = _get_lc()
        axioms = [{"type": "layer", "name": "spore", "config": {"priority": 1}}]
        result = lc.compile_from_axioms(axioms)
        assert result["status"] == "compiled"
        assert "spore" in result["genome"]["layers"]

    def test_rule_axiom(self):
        lc = _get_lc()
        axioms = [{"type": "rule", "value": "no-reverse-imports"}]
        result = lc.compile_from_axioms(axioms)
        assert "no-reverse-imports" in result["genome"]["rules"]

    def test_constraint_axiom(self):
        lc = _get_lc()
        axioms = [{"type": "constraint", "value": "max-depth-5"}]
        result = lc.compile_from_axioms(axioms)
        assert "max-depth-5" in result["genome"]["constraints"]

    def test_mixed_axioms(self):
        lc = _get_lc()
        axioms = [
            {"type": "layer", "name": "core", "config": {}},
            {"type": "rule", "value": "immutable"},
            {"type": "unknown", "data": 42},
        ]
        result = lc.compile_from_axioms(axioms)
        assert result["genome"]["axioms_count"] == 3

    def test_invalid_axiom_type(self):
        lc = _get_lc()
        result = lc.compile_from_axioms(["not-a-dict"])
        assert result["status"] == "partial"
        assert len(result["errors"]) > 0

    def test_missing_type_key(self):
        lc = _get_lc()
        result = lc.compile_from_axioms([{"value": "x"}])
        assert result["status"] == "partial"

    def test_version_generated(self):
        lc = _get_lc()
        result = lc.compile_from_axioms([{"type": "rule", "value": "r1"}])
        assert len(result["genome"]["version"]) == 16


class TestValidateGenome:
    def test_valid_genome(self):
        lc = _get_lc()
        genome = {"version": "abc", "layers": {"core": {}}, "rules": []}
        valid, errors = lc.validate_genome(genome)
        assert valid is True

    def test_missing_version(self):
        lc = _get_lc()
        valid, errors = lc.validate_genome({"layers": {"x": {}}})
        assert valid is False

    def test_empty_layers(self):
        lc = _get_lc()
        valid, errors = lc.validate_genome({"version": "v1", "layers": {}})
        assert valid is False

    def test_not_a_dict(self):
        lc = _get_lc()
        valid, errors = lc.validate_genome("string")
        assert valid is False


class TestMergeGenomes:
    def test_merge_disjoint(self):
        lc = _get_lc()
        merged = lc.merge_genomes({"a": 1}, {"b": 2})
        assert merged == {"a": 1, "b": 2}

    def test_overlay_wins(self):
        lc = _get_lc()
        merged = lc.merge_genomes({"x": "old"}, {"x": "new"})
        assert merged["x"] == "new"

    def test_merge_dicts(self):
        lc = _get_lc()
        merged = lc.merge_genomes({"d": {"a": 1}}, {"d": {"b": 2}})
        assert merged["d"] == {"a": 1, "b": 2}

    def test_merge_lists(self):
        lc = _get_lc()
        merged = lc.merge_genomes({"r": [1, 2]}, {"r": [3]})
        assert merged["r"] == [1, 2, 3]
