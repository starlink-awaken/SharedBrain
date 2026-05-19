from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: "[!!] TEST_PHENOTYPE_ENGINE"
Summary: 'Unit tests for PhenotypeEngine genome-to-phenotype expression.'
Tags:
- test
- genesis
- phenotype
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Phenotype Engine ≡ Test
# 内涵 ≝ {Test, Phenotype, Engine}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestPhenotypeEngine)}
# 功能 ⊢ {Test_Phenotype, Phenotype_Engine, Engine_Init}
# =============================================================================



import threading

import pytest

from organs.D_Genesis.organs.phenotype_engine import (
    ExpressionProfile,
    Gene,
    Phenotype,
    PhenotypeEngine,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_gene(
    gid: str = "g1",
    name: str = "trait_a",
    value: object = 42,
    level: float = 1.0,
    conditions: dict | None = None,
) -> Gene:
    return Gene(
        gene_id=gid, name=name, value=value, expression_level=level, conditions=conditions or {}
    )


def _simple_genome() -> dict[str, Gene]:
    return {
        "g1": _make_gene("g1", "speed", 10, 0.9),
        "g2": _make_gene("g2", "strength", 20, 0.6),
        "g3": _make_gene("g3", "stealth", 5, 0.1),  # below threshold
    }


# ---------------------------------------------------------------------------
# TestInit
# ---------------------------------------------------------------------------


class TestInit:
    def test_default_construction(self) -> None:
        engine = PhenotypeEngine()
        assert engine.get_genome() == {}

    def test_custom_config(self) -> None:
        engine = PhenotypeEngine(config={"key": "val"})
        assert engine._config == {"key": "val"}


# ---------------------------------------------------------------------------
# TestGenomeLoading
# ---------------------------------------------------------------------------


class TestGenomeLoading:
    def test_load_and_retrieve(self) -> None:
        engine = PhenotypeEngine()
        genome = _simple_genome()
        engine.load_genome(genome)
        result = engine.get_genome()
        assert set(result.keys()) == {"g1", "g2", "g3"}

    def test_load_replaces_previous(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({"g1": _make_gene("g1")})
        engine.load_genome({"g2": _make_gene("g2", "other")})
        assert "g1" not in engine.get_genome()
        assert "g2" in engine.get_genome()

    def test_genome_is_copy(self) -> None:
        engine = PhenotypeEngine()
        genome = _simple_genome()
        engine.load_genome(genome)
        genome["g_new"] = _make_gene("g_new")
        assert "g_new" not in engine.get_genome()


# ---------------------------------------------------------------------------
# TestEnvironment
# ---------------------------------------------------------------------------


class TestEnvironment:
    def test_set_environment(self) -> None:
        engine = PhenotypeEngine()
        engine.set_environment({"temp": "hot"})
        assert engine._environment == {"temp": "hot"}

    def test_apply_modifier_boosts(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({"g1": _make_gene("g1", level=0.5)})
        result = engine.apply_modifier("g1", 1.5)
        assert result == pytest.approx(0.75)

    def test_apply_modifier_clamps_to_zero(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({"g1": _make_gene("g1", level=0.5)})
        result = engine.apply_modifier("g1", 0.0)
        assert result == 0.0

    def test_apply_modifier_clamps_to_one(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({"g1": _make_gene("g1", level=0.8)})
        result = engine.apply_modifier("g1", 2.0)
        assert result == 1.0

    def test_apply_modifier_unknown_gene_raises(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({})
        with pytest.raises(KeyError):
            engine.apply_modifier("missing", 1.0)


# ---------------------------------------------------------------------------
# TestExpression
# ---------------------------------------------------------------------------


class TestExpression:
    def test_basic_expression(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome(_simple_genome())
        pheno = engine.express()
        assert "speed" in pheno.traits
        assert "strength" in pheno.traits
        assert "stealth" not in pheno.traits  # level 0.1 < 0.3

    def test_expression_with_env_override(self) -> None:
        engine = PhenotypeEngine()
        engine.set_environment({"base": True})
        engine.load_genome(_simple_genome())
        pheno = engine.express(environment={"extra": True})
        assert pheno.environment.get("base") is True
        assert pheno.environment.get("extra") is True

    def test_source_genes_populated(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome(_simple_genome())
        pheno = engine.express()
        assert "g1" in pheno.source_genes
        assert "g3" not in pheno.source_genes

    def test_expression_conditions_boost(self) -> None:
        gene = Gene(
            gene_id="gc",
            name="camo",
            value=True,
            expression_level=0.25,
            conditions={"terrain": "forest"},
        )
        engine = PhenotypeEngine()
        engine.load_genome({"gc": gene})
        # Without matching condition — 0.25 * 0.7 = 0.175 (suppressed)
        pheno_miss = engine.express(environment={"terrain": "desert"})
        assert "camo" not in pheno_miss.traits
        # With matching condition — 0.25 * 1.2 = 0.30 (at threshold)
        pheno_hit = engine.express(environment={"terrain": "forest"})
        assert "camo" in pheno_hit.traits


# ---------------------------------------------------------------------------
# TestFitness
# ---------------------------------------------------------------------------


class TestFitness:
    def test_default_fitness(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome(_simple_genome())
        pheno = engine.express()
        score = engine.evaluate_fitness(pheno)
        assert 0.0 <= score <= 1.0

    def test_criteria_exact_match(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({"g1": _make_gene("g1", "speed", 10, 1.0)})
        pheno = engine.express()
        score = engine.evaluate_fitness(pheno, criteria={"speed": 10})
        assert score == 1.0

    def test_criteria_partial_match(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({"g1": _make_gene("g1", "speed", 10, 1.0)})
        pheno = engine.express()
        score = engine.evaluate_fitness(pheno, criteria={"speed": 20})
        assert 0.0 < score < 1.0

    def test_criteria_missing_trait_scores_zero(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({"g1": _make_gene("g1", "speed", 10, 1.0)})
        pheno = engine.express()
        score = engine.evaluate_fitness(pheno, criteria={"flight": True})
        assert score == 0.0


# ---------------------------------------------------------------------------
# TestAnalysis
# ---------------------------------------------------------------------------


class TestAnalysis:
    def test_compare_phenotypes(self) -> None:
        a = Phenotype("p1", {"speed": 10, "stealth": 5}, ["g1", "g3"], {})
        b = Phenotype("p2", {"speed": 12, "armor": 8}, ["g1", "g4"], {}, fitness=0.5)
        result = PhenotypeEngine().compare_phenotypes(a, b)
        assert "speed" in result["shared_traits"]
        assert "stealth" in result["only_a"]
        assert "armor" in result["only_b"]
        assert result["fitness_delta"] == pytest.approx(0.5)

    def test_predict_expression(self) -> None:
        gene = Gene("g1", "speed", 10, 0.8, conditions={"terrain": "flat"})
        engine = PhenotypeEngine()
        engine.load_genome({"g1": gene})
        level = engine.predict_expression("g1", {"terrain": "flat"})
        assert level > 0.8  # boost from matching condition

    def test_predict_expression_missing_gene(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome({})
        with pytest.raises(KeyError):
            engine.predict_expression("missing", {})

    def test_get_dominant_traits(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome(_simple_genome())
        dom = engine.get_dominant_traits(2)
        assert isinstance(dom, list)
        assert len(dom) <= 2

    def test_get_suppressed_genes(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome(_simple_genome())
        suppressed = engine.get_suppressed_genes()
        assert "g3" in suppressed
        assert "g1" not in suppressed


# ---------------------------------------------------------------------------
# TestExpressionProfile
# ---------------------------------------------------------------------------


class TestExpressionProfile:
    def test_profile_structure(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome(_simple_genome())
        engine.express()
        profile = engine.get_expression_profile()
        assert isinstance(profile, ExpressionProfile)
        assert profile.expressed_genes == 2
        assert profile.suppressed_genes == 1
        assert profile.trait_count == 2


# ---------------------------------------------------------------------------
# TestThreadSafety
# ---------------------------------------------------------------------------


class TestThreadSafety:
    def test_concurrent_express(self) -> None:
        engine = PhenotypeEngine()
        engine.load_genome(_simple_genome())
        results: list[Phenotype] = []
        errors: list[Exception] = []

        def _work() -> None:
            try:
                results.append(engine.express())
            except (OSError, RuntimeError, ValueError) as exc:
                errors.append(exc)

        threads = [threading.Thread(target=_work) for _ in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)

        assert not errors
        assert len(results) == 8
