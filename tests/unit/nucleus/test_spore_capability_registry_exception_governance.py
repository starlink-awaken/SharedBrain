# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

import os

import pytest

import tests.unit.nucleus.test_spore_capability_registry as registry_tests


class ExternalRegistryRuntimeError(RuntimeError):
    """RuntimeError raised by an external registry dependency."""


class _FakeRegistry:
    def heartbeat(self, *_args, **_kwargs) -> None:
        raise ExternalRegistryRuntimeError("heartbeat boom")


class _FakeSubmitRegistry:
    def submit_task(self, *_args, **_kwargs) -> str:
        raise ExternalRegistryRuntimeError("submit boom")


def test_heartbeat_unregistered_propagates_external_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        registry_tests, "_make_registry", lambda: (_FakeRegistry(), "/tmp/nonexistent")
    )
    monkeypatch.setattr(os.path, "exists", lambda _path: False)

    with pytest.raises(ExternalRegistryRuntimeError, match="heartbeat boom"):
        registry_tests.TestCapabilityRegistryHeartbeat().test_heartbeat_unregistered()


def test_submit_task_no_available_agent_propagates_external_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        registry_tests,
        "_make_registry",
        lambda: (_FakeSubmitRegistry(), "/tmp/nonexistent"),
    )
    monkeypatch.setattr(os.path, "exists", lambda _path: False)

    with pytest.raises(ExternalRegistryRuntimeError, match="submit boom"):
        registry_tests.TestCapabilityRegistrySubmitTask().test_submit_task_no_available_agent()
