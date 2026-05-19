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
# Test Spore Capability Registry Exception Governance ≡ Test
# 内涵 ≝ {Test, Spore, Capability, Registry, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSporeCapabilityRegistryExceptionGovernance)}
# 功能 ⊢ {Test_Spore, Spore_Capability, Capability_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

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
