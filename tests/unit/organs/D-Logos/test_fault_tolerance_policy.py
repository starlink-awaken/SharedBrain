from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Unit tests for FaultTolerancePolicy organ
---
"""


import textwrap

import pytest

from organs.D_Logos.organs.fault_tolerance_policy import (
    FaultContext,
    FaultDecision,
    FaultMode,
    FaultTolerancePolicy,
    PolicyConfig,
)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test FaultTolerancePolicy ≡ Test
# 内涵 ≝ {Test, Fault, Tolerance, Policy}
# 外延 ≝ {e | e ∈ D-Logos ∧ tests(e, FaultTolerancePolicy)}
# 功能 ⊢ {Test_Evaluate, Test_Retry, Test_SoulOverride}
# =============================================================================


# ---------------------------------------------------------------------------
# FaultMode enum
# ---------------------------------------------------------------------------


class TestFaultMode:
    """FaultMode enum contains expected members."""

    def test_fail_open_value(self):
        assert FaultMode.FAIL_OPEN.value == "fail_open"

    def test_fail_closed_value(self):
        assert FaultMode.FAIL_CLOSED.value == "fail_closed"

    def test_adaptive_value(self):
        assert FaultMode.ADAPTIVE.value == "adaptive"

    def test_enum_members_count(self):
        assert len(FaultMode) == 3


# ---------------------------------------------------------------------------
# FaultContext creation
# ---------------------------------------------------------------------------


class TestFaultContext:
    """FaultContext dataclass creation and defaults."""

    def test_required_fields(self):
        ctx = FaultContext(
            operation="test_op",
            severity="low",
            system_health=0.9,
        )
        assert ctx.operation == "test_op"
        assert ctx.severity == "low"
        assert ctx.system_health == 0.9
        assert ctx.retry_count == 0
        assert ctx.last_error is None

    def test_optional_fields(self):
        ctx = FaultContext(
            operation="op",
            severity="high",
            system_health=0.5,
            retry_count=2,
            last_error="timeout",
        )
        assert ctx.retry_count == 2
        assert ctx.last_error == "timeout"


# ---------------------------------------------------------------------------
# PolicyConfig defaults
# ---------------------------------------------------------------------------


class TestPolicyConfig:
    """PolicyConfig dataclass defaults are sensible."""

    def test_defaults(self):
        cfg = PolicyConfig()
        assert cfg.default_mode == FaultMode.ADAPTIVE
        assert cfg.health_threshold == 0.5
        assert cfg.max_retries == 3
        assert cfg.base_retry_delay == 1.0
        assert cfg.critical_operations == []
        assert cfg.soul_overrides == {}

    def test_custom_values(self):
        cfg = PolicyConfig(
            default_mode=FaultMode.FAIL_CLOSED,
            max_retries=5,
            critical_operations=["deploy"],
        )
        assert cfg.default_mode == FaultMode.FAIL_CLOSED
        assert cfg.max_retries == 5
        assert cfg.critical_operations == ["deploy"]


# ---------------------------------------------------------------------------
# FaultDecision
# ---------------------------------------------------------------------------


class TestFaultDecision:
    """FaultDecision dataclass creation."""

    def test_creation(self):
        d = FaultDecision(
            mode=FaultMode.ADAPTIVE,
            allow=True,
            reason="test",
        )
        assert d.mode == FaultMode.ADAPTIVE
        assert d.allow is True
        assert d.reason == "test"
        assert d.fallback_action is None
        assert d.should_retry is False
        assert d.retry_delay == 0.0


# ---------------------------------------------------------------------------
# evaluate() — FAIL_OPEN mode
# ---------------------------------------------------------------------------


class TestEvaluateFailOpen:
    """In FAIL_OPEN mode, evaluate() always allows."""

    @pytest.fixture()
    def policy(self):
        cfg = PolicyConfig(default_mode=FaultMode.FAIL_OPEN)
        return FaultTolerancePolicy(config=cfg)

    def test_allows_low_severity(self, policy):
        decision = policy.evaluate(
            FaultContext(operation="read", severity="low", system_health=0.9),
        )
        assert decision.allow is True
        assert decision.mode == FaultMode.FAIL_OPEN

    def test_allows_critical_severity(self, policy):
        """Even critical *severity* is allowed (not a critical *operation*)."""
        decision = policy.evaluate(
            FaultContext(operation="read", severity="critical", system_health=0.1),
        )
        assert decision.allow is True

    def test_allows_zero_health(self, policy):
        decision = policy.evaluate(
            FaultContext(operation="read", severity="high", system_health=0.0),
        )
        assert decision.allow is True


# ---------------------------------------------------------------------------
# evaluate() — FAIL_CLOSED mode
# ---------------------------------------------------------------------------


class TestEvaluateFailClosed:
    """In FAIL_CLOSED mode, evaluate() always denies."""

    @pytest.fixture()
    def policy(self):
        cfg = PolicyConfig(default_mode=FaultMode.FAIL_CLOSED)
        return FaultTolerancePolicy(config=cfg)

    def test_denies_low_severity(self, policy):
        decision = policy.evaluate(
            FaultContext(operation="read", severity="low", system_health=1.0),
        )
        assert decision.allow is False
        assert decision.mode == FaultMode.FAIL_CLOSED

    def test_denies_high_health(self, policy):
        decision = policy.evaluate(
            FaultContext(operation="read", severity="low", system_health=1.0),
        )
        assert decision.allow is False

    def test_provides_fallback(self, policy):
        decision = policy.evaluate(
            FaultContext(operation="read", severity="medium", system_health=0.5),
        )
        assert decision.fallback_action is not None


# ---------------------------------------------------------------------------
# evaluate() — ADAPTIVE mode
# ---------------------------------------------------------------------------


class TestEvaluateAdaptive:
    """ADAPTIVE mode uses health + severity formula."""

    @pytest.fixture()
    def policy(self):
        return FaultTolerancePolicy()  # default is ADAPTIVE

    def test_healthy_system_low_severity_allows(self, policy):
        """health=0.9 > threshold=0.3 (low, weight=0) → allow."""
        decision = policy.evaluate(
            FaultContext(operation="read", severity="low", system_health=0.9),
        )
        assert decision.allow is True
        assert decision.mode == FaultMode.ADAPTIVE

    def test_healthy_system_critical_severity_allows(self, policy):
        """health=0.95 > threshold=0.9 (critical, weight=3) → allow."""
        decision = policy.evaluate(
            FaultContext(operation="read", severity="critical", system_health=0.95),
        )
        assert decision.allow is True

    def test_degraded_system_critical_severity_denies(self, policy):
        """health=0.5 <= threshold=0.9 (critical, weight=3) → deny."""
        decision = policy.evaluate(
            FaultContext(operation="read", severity="critical", system_health=0.5),
        )
        assert decision.allow is False

    def test_low_health_medium_severity_denies(self, policy):
        """health=0.4 <= threshold=0.5 (medium, weight=1) → deny."""
        decision = policy.evaluate(
            FaultContext(operation="read", severity="medium", system_health=0.4),
        )
        assert decision.allow is False

    def test_boundary_not_allow_equal(self, policy):
        """Exactly at threshold → deny (strict >)."""
        # threshold for high (weight=2) = 0.3 + 0.4 = 0.7
        decision = policy.evaluate(
            FaultContext(operation="read", severity="high", system_health=0.7),
        )
        assert decision.allow is False

    def test_adaptive_fallback_on_deny(self, policy):
        decision = policy.evaluate(
            FaultContext(operation="read", severity="critical", system_health=0.1),
        )
        assert decision.allow is False
        assert decision.fallback_action is not None

    def test_update_system_health_affects_decision(self, policy):
        """After lowering health, adaptive mode should deny."""
        policy.update_system_health(0.2)
        decision = policy.evaluate(
            FaultContext(operation="read", severity="high", system_health=0.2),
        )
        # threshold for high = 0.7; health=0.2 → deny
        assert decision.allow is False


# ---------------------------------------------------------------------------
# Critical operations
# ---------------------------------------------------------------------------


class TestCriticalOperations:
    """Critical operations always evaluate as fail-closed."""

    def test_critical_op_always_denied(self):
        cfg = PolicyConfig(
            default_mode=FaultMode.FAIL_OPEN,
            critical_operations=["deploy"],
        )
        policy = FaultTolerancePolicy(config=cfg)
        decision = policy.evaluate(
            FaultContext(operation="deploy", severity="low", system_health=1.0),
        )
        assert decision.allow is False
        assert decision.mode == FaultMode.FAIL_CLOSED

    def test_register_critical_operation(self):
        policy = FaultTolerancePolicy(
            config=PolicyConfig(default_mode=FaultMode.FAIL_OPEN),
        )
        policy.register_critical_operation("shutdown")
        decision = policy.evaluate(
            FaultContext(operation="shutdown", severity="low", system_health=1.0),
        )
        assert decision.allow is False

    def test_register_duplicate_is_idempotent(self):
        policy = FaultTolerancePolicy()
        policy.register_critical_operation("x")
        policy.register_critical_operation("x")
        assert policy._config.critical_operations.count("x") == 1


# ---------------------------------------------------------------------------
# Retry delay — exponential back-off
# ---------------------------------------------------------------------------


class TestRetryDelay:
    """get_retry_delay implements exponential back-off capped at 60 s."""

    @pytest.fixture()
    def policy(self):
        return FaultTolerancePolicy(
            config=PolicyConfig(base_retry_delay=1.0),
        )

    def test_first_retry(self, policy):
        ctx = FaultContext(operation="x", severity="low", system_health=0.5, retry_count=0)
        assert policy.get_retry_delay(ctx) == pytest.approx(1.0)

    def test_second_retry(self, policy):
        ctx = FaultContext(operation="x", severity="low", system_health=0.5, retry_count=1)
        assert policy.get_retry_delay(ctx) == pytest.approx(2.0)

    def test_third_retry(self, policy):
        ctx = FaultContext(operation="x", severity="low", system_health=0.5, retry_count=2)
        assert policy.get_retry_delay(ctx) == pytest.approx(4.0)

    def test_capped_at_60(self, policy):
        ctx = FaultContext(operation="x", severity="low", system_health=0.5, retry_count=10)
        assert policy.get_retry_delay(ctx) == pytest.approx(60.0)

    def test_custom_base_delay(self):
        policy = FaultTolerancePolicy(config=PolicyConfig(base_retry_delay=2.0))
        ctx = FaultContext(operation="x", severity="low", system_health=0.5, retry_count=2)
        assert policy.get_retry_delay(ctx) == pytest.approx(8.0)


# ---------------------------------------------------------------------------
# load_soul_overrides
# ---------------------------------------------------------------------------


class TestLoadSoulOverrides:
    """docs/archive/root_cleanup_20260428/SOUL.md parsing for fault-tolerance axioms."""

    def test_parses_fault_mode_directive(self, tmp_path):
        soul = tmp_path / "docs/archive/root_cleanup_20260428/SOUL.md"
        soul.parent.mkdir(parents=True, exist_ok=True)
        soul.write_text(
            textwrap.dedent("""\
                # Constitution
                fault_mode: deploy -> FAIL_CLOSED
                tolerance: read_docs -> FAIL_OPEN
            """),
        )
        policy = FaultTolerancePolicy()
        count = policy.load_soul_overrides(str(soul))
        assert count == 2
        assert policy._config.soul_overrides["deploy"] == FaultMode.FAIL_CLOSED
        assert policy._config.soul_overrides["read_docs"] == FaultMode.FAIL_OPEN

    def test_parses_resilience_directive(self, tmp_path):
        soul = tmp_path / "docs/archive/root_cleanup_20260428/SOUL.md"
        soul.parent.mkdir(parents=True, exist_ok=True)
        soul.write_text("resilience: healing → ADAPTIVE\n")
        policy = FaultTolerancePolicy()
        count = policy.load_soul_overrides(str(soul))
        assert count == 1
        assert policy._config.soul_overrides["healing"] == FaultMode.ADAPTIVE

    def test_missing_soul_returns_zero(self, tmp_path):
        policy = FaultTolerancePolicy()
        count = policy.load_soul_overrides(str(tmp_path / "nonexistent.md"))
        assert count == 0

    def test_unparseable_lines_skipped(self, tmp_path):
        soul = tmp_path / "docs/archive/root_cleanup_20260428/SOUL.md"
        soul.parent.mkdir(parents=True, exist_ok=True)
        soul.write_text("some random content\nno directives here\n")
        policy = FaultTolerancePolicy()
        count = policy.load_soul_overrides(str(soul))
        assert count == 0

    def test_soul_override_affects_evaluate(self, tmp_path):
        soul = tmp_path / "docs/archive/root_cleanup_20260428/SOUL.md"
        soul.parent.mkdir(parents=True, exist_ok=True)
        soul.write_text("fault_mode: scan -> FAIL_CLOSED\n")
        policy = FaultTolerancePolicy()
        policy.load_soul_overrides(str(soul))
        decision = policy.evaluate(
            FaultContext(operation="scan", severity="low", system_health=1.0),
        )
        assert decision.allow is False
        assert decision.mode == FaultMode.FAIL_CLOSED


# ---------------------------------------------------------------------------
# get_policy_summary
# ---------------------------------------------------------------------------


class TestPolicySummary:
    """get_policy_summary returns correct structure and stats."""

    def test_initial_summary(self):
        policy = FaultTolerancePolicy()
        summary = policy.get_policy_summary()
        assert summary["default_mode"] == "adaptive"
        assert summary["system_health"] == 1.0
        assert summary["stats"]["total"] == 0

    def test_summary_reflects_evaluations(self):
        policy = FaultTolerancePolicy(
            config=PolicyConfig(default_mode=FaultMode.FAIL_OPEN),
        )
        policy.evaluate(
            FaultContext(operation="a", severity="low", system_health=0.9),
        )
        policy.evaluate(
            FaultContext(operation="b", severity="low", system_health=0.9),
        )
        summary = policy.get_policy_summary()
        assert summary["stats"]["total"] == 2
        assert summary["stats"]["allowed"] == 2

    def test_summary_has_critical_ops(self):
        policy = FaultTolerancePolicy()
        policy.register_critical_operation("deploy")
        summary = policy.get_policy_summary()
        assert "deploy" in summary["critical_operations"]


# ---------------------------------------------------------------------------
# Decision statistics tracking
# ---------------------------------------------------------------------------


class TestStatisticsTracking:
    """Stats counters are updated correctly across evaluations."""

    def test_stats_track_allow_deny(self):
        cfg = PolicyConfig(
            default_mode=FaultMode.FAIL_OPEN,
            critical_operations=["deploy"],
        )
        policy = FaultTolerancePolicy(config=cfg)

        # Allowed (fail-open)
        policy.evaluate(FaultContext(operation="read", severity="low", system_health=1.0))
        # Denied (critical op)
        policy.evaluate(FaultContext(operation="deploy", severity="low", system_health=1.0))

        stats = policy.get_policy_summary()["stats"]
        assert stats["total"] == 2
        assert stats["allowed"] == 1
        assert stats["denied"] == 1

    def test_retry_stat_tracked(self):
        cfg = PolicyConfig(default_mode=FaultMode.FAIL_CLOSED, max_retries=3)
        policy = FaultTolerancePolicy(config=cfg)
        policy.evaluate(
            FaultContext(operation="x", severity="low", system_health=0.5, retry_count=0),
        )
        stats = policy.get_policy_summary()["stats"]
        assert stats["retries"] >= 1


# ---------------------------------------------------------------------------
# update_system_health
# ---------------------------------------------------------------------------


class TestUpdateSystemHealth:
    """update_system_health clamps values to [0, 1]."""

    def test_normal_update(self):
        policy = FaultTolerancePolicy()
        policy.update_system_health(0.6)
        assert policy._system_health == pytest.approx(0.6)

    def test_clamp_above_one(self):
        policy = FaultTolerancePolicy()
        policy.update_system_health(1.5)
        assert policy._system_health == pytest.approx(1.0)

    def test_clamp_below_zero(self):
        policy = FaultTolerancePolicy()
        policy.update_system_health(-0.3)
        assert policy._system_health == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# BOS-URI call() handler
# ---------------------------------------------------------------------------


class TestCallHandler:
    """call() dispatches to _handle_* methods."""

    def test_evaluate_action(self):
        policy = FaultTolerancePolicy()
        result = policy.call(
            "evaluate", {"operation": "test", "severity": "low", "system_health": 0.9}
        )
        assert result["status"] == "ok"
        assert result["allow"] is True

    def test_summary_action(self):
        policy = FaultTolerancePolicy()
        result = policy.call("summary")
        assert result["status"] == "ok"
        assert "default_mode" in result

    def test_unknown_action(self):
        policy = FaultTolerancePolicy()
        result = policy.call("nonexistent")
        assert result["status"] == "error"
