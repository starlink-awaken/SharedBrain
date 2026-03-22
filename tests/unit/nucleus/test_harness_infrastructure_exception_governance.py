# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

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
