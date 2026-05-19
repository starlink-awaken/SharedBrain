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
# Test Harness Infrastructure Exception Governance ≡ Test
# 内涵 ≝ {Test, Harness, Infrastructure, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarnessInfrastructureExceptionGovernance)}
# 功能 ⊢ {Test_Harness, Harness_Infrastructure, Infrastructure_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import pytest

import tests.unit.nucleus.test_harness_infrastructure as harness_tests


class ExternalHarnessRuntimeError(RuntimeError):
    """RuntimeError raised by an external harness integration."""


def test_record_reshaper_request_propagates_external_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import nucleus.Z_Microkernel.infrastructure.monitoring.harness_metrics as harness_metrics

    monkeypatch.setattr(
        harness_metrics,
        "record_reshaper_request",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            ExternalHarnessRuntimeError("metrics boom")
        ),
    )

    with pytest.raises(ExternalHarnessRuntimeError, match="metrics boom"):
        harness_tests.TestHarnessMetrics().test_record_reshaper_request()


def test_logger_reshape_event_propagates_external_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from nucleus.Z_Microkernel.infrastructure.monitoring.harness_logger import HarnessLogger

    monkeypatch.setattr(
        HarnessLogger,
        "reshape_event",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(ExternalHarnessRuntimeError("logger boom")),
    )

    with pytest.raises(ExternalHarnessRuntimeError, match="logger boom"):
        harness_tests.TestHarnessLogger().test_logger_reshape_event()
