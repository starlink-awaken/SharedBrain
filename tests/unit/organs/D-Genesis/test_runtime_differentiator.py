from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Summary: Unit tests for RuntimeDifferentiator — dynamic organ specialization engine.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Runtime Differentiator ≡ Test
# 内涵 ≝ {Test, Runtime, Differentiator}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestRuntimeDifferentiator)}
# 功能 ⊢ {Test_Runtime, Runtime_Differentiator, Differentiator_Init}
# =============================================================================



from types import SimpleNamespace

import pytest

from organs.D_Genesis.organs.runtime_differentiator import (
    OrganSpecialization,
    RuntimeContext,
    RuntimeDifferentiator,
    SpecializationRule,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def differ() -> RuntimeDifferentiator:
    return RuntimeDifferentiator()


@pytest.fixture()
def high_load_rule() -> SpecializationRule:
    return SpecializationRule(
        name="high_load",
        priority=10,
        condition={"load_factor": {">": 0.8}},
        specialization_name="high_throughput",
        config_overrides={"max_concurrent": 20, "timeout_s": 5},
    )


@pytest.fixture()
def low_error_rule() -> SpecializationRule:
    return SpecializationRule(
        name="low_error",
        priority=5,
        condition={"error_rate": {"<": 0.05}, "throughput_rps": {">": 100}},
        specialization_name="turbo",
        config_overrides={"mode": "turbo"},
    )


@pytest.fixture()
def domain_rule() -> SpecializationRule:
    return SpecializationRule(
        name="code_gen_focus",
        priority=1,
        condition={"domain_focus": {"==": "code_generation"}},
        specialization_name="code_gen",
        config_overrides={"model": "gpt-4"},
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestRegisterRule:
    def test_register_rule_stores_rule(
        self, differ: RuntimeDifferentiator, high_load_rule: SpecializationRule
    ) -> None:
        differ.register_rule(high_load_rule)
        assert len(differ._rules) == 1
        assert differ._rules[0].name == "high_load"


class TestEvaluate:
    def test_matching_condition_returns_specialization(
        self, differ: RuntimeDifferentiator, high_load_rule: SpecializationRule
    ) -> None:
        differ.register_rule(high_load_rule)
        ctx = RuntimeContext(organ_id="organ-1", load_factor=0.9)
        result = differ.evaluate("organ-1", ctx)
        assert result is not None
        assert result.name == "high_throughput"

    def test_non_matching_condition_returns_none(
        self, differ: RuntimeDifferentiator, high_load_rule: SpecializationRule
    ) -> None:
        differ.register_rule(high_load_rule)
        ctx = RuntimeContext(organ_id="organ-1", load_factor=0.3)
        result = differ.evaluate("organ-1", ctx)
        assert result is None

    def test_multiple_conditions_and_logic(
        self, differ: RuntimeDifferentiator, low_error_rule: SpecializationRule
    ) -> None:
        differ.register_rule(low_error_rule)
        ctx_pass = RuntimeContext(organ_id="o1", error_rate=0.01, throughput_rps=200)
        ctx_fail = RuntimeContext(organ_id="o1", error_rate=0.01, throughput_rps=50)
        assert differ.evaluate("o1", ctx_pass) is not None
        assert differ.evaluate("o1", ctx_fail) is None

    def test_string_equality_condition(
        self, differ: RuntimeDifferentiator, domain_rule: SpecializationRule
    ) -> None:
        differ.register_rule(domain_rule)
        ctx = RuntimeContext(organ_id="o1", domain_focus="code_generation")
        result = differ.evaluate("o1", ctx)
        assert result is not None
        assert result.name == "code_gen"

    def test_priority_ordering_higher_wins(self, differ: RuntimeDifferentiator) -> None:
        low = SpecializationRule(
            name="low_pri",
            priority=1,
            condition={"load_factor": {">": 0.5}},
            specialization_name="low_spec",
            config_overrides={},
        )
        high = SpecializationRule(
            name="high_pri",
            priority=100,
            condition={"load_factor": {">": 0.5}},
            specialization_name="high_spec",
            config_overrides={},
        )
        # Register low first, but high priority should still win
        differ.register_rule(low)
        differ.register_rule(high)
        ctx = RuntimeContext(organ_id="o1", load_factor=0.9)
        result = differ.evaluate("o1", ctx)
        assert result is not None
        assert result.name == "high_spec"


class TestApplySpecialization:
    def test_stores_original_config(self, differ: RuntimeDifferentiator) -> None:
        organ = SimpleNamespace(max_concurrent=5, timeout_s=30)
        spec = OrganSpecialization(
            name="fast",
            organ_id="o1",
            config_overrides={"max_concurrent": 20, "timeout_s": 5},
        )
        assert differ.apply_specialization("o1", spec, organ) is True
        assert spec.original_config == {"max_concurrent": 5, "timeout_s": 30}

    def test_sets_config_overrides_on_organ(self, differ: RuntimeDifferentiator) -> None:
        organ = SimpleNamespace(max_concurrent=5, timeout_s=30)
        spec = OrganSpecialization(
            name="fast",
            organ_id="o1",
            config_overrides={"max_concurrent": 20, "timeout_s": 5},
        )
        differ.apply_specialization("o1", spec, organ)
        assert organ.max_concurrent == 20
        assert organ.timeout_s == 5

    def test_no_double_specialization(self, differ: RuntimeDifferentiator) -> None:
        spec1 = OrganSpecialization(name="first", organ_id="o1", config_overrides={"x": 1})
        spec2 = OrganSpecialization(name="second", organ_id="o1", config_overrides={"x": 2})
        assert differ.apply_specialization("o1", spec1) is True
        assert differ.apply_specialization("o1", spec2) is False


class TestRollback:
    def test_rollback_restores_original_config(self, differ: RuntimeDifferentiator) -> None:
        organ = SimpleNamespace(max_concurrent=5, timeout_s=30)
        spec = OrganSpecialization(
            name="fast",
            organ_id="o1",
            config_overrides={"max_concurrent": 20, "timeout_s": 5},
        )
        differ.apply_specialization("o1", spec, organ)
        assert organ.max_concurrent == 20
        differ.rollback("o1", organ)
        assert organ.max_concurrent == 5
        assert organ.timeout_s == 30

    def test_rollback_nonexistent_returns_false(self, differ: RuntimeDifferentiator) -> None:
        assert differ.rollback("nonexistent") is False


class TestAutoDifferentiate:
    def test_full_cycle(
        self, differ: RuntimeDifferentiator, high_load_rule: SpecializationRule
    ) -> None:
        differ.register_rule(high_load_rule)
        organ = SimpleNamespace(max_concurrent=5, timeout_s=30)
        ctx = RuntimeContext(organ_id="o1", load_factor=0.95)
        result = differ.auto_differentiate("o1", ctx, organ)
        assert result["action"] == "specialized"
        assert result["applied"] is True
        assert result["spec"] == "high_throughput"
        assert organ.max_concurrent == 20

    def test_no_match_returns_none_action(
        self, differ: RuntimeDifferentiator, high_load_rule: SpecializationRule
    ) -> None:
        differ.register_rule(high_load_rule)
        ctx = RuntimeContext(organ_id="o1", load_factor=0.1)
        result = differ.auto_differentiate("o1", ctx)
        assert result["action"] == "none"


class TestQueries:
    def test_get_active_specializations(self, differ: RuntimeDifferentiator) -> None:
        spec = OrganSpecialization(name="s1", organ_id="o1", config_overrides={"a": 1})
        differ.apply_specialization("o1", spec)
        active = differ.get_active_specializations()
        assert "o1" in active
        assert active["o1"].name == "s1"

    def test_differentiation_history_records_events(self, differ: RuntimeDifferentiator) -> None:
        spec = OrganSpecialization(name="s1", organ_id="o1", config_overrides={"a": 1})
        differ.apply_specialization("o1", spec)
        differ.rollback("o1")
        history = differ.get_differentiation_history()
        assert len(history) == 2
        assert history[0]["event"] == "specialized"
        assert history[1]["event"] == "rolled_back"

    def test_history_filtered_by_organ_id(self, differ: RuntimeDifferentiator) -> None:
        s1 = OrganSpecialization(name="a", organ_id="o1", config_overrides={})
        s2 = OrganSpecialization(name="b", organ_id="o2", config_overrides={})
        differ.apply_specialization("o1", s1)
        differ.apply_specialization("o2", s2)
        assert len(differ.get_differentiation_history("o1")) == 1
        assert len(differ.get_differentiation_history("o2")) == 1
