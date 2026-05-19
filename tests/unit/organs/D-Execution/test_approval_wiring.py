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
# Test Approval Wiring ≡ Test
# 内涵 ≝ {Test, Approval, Wiring}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestApprovalWiring)}
# 功能 ⊢ {Test_Approval, Approval_Wiring, Wiring_Init}
# =============================================================================

# ---
# Type: test
# Status: active
# Layer: D-Execution
# Summary: Unit tests for requires_approval enforcement and rate limiter init wiring
# Owner: SharedBrain
# Version: 1.0.0
# Authority: organs/D-Execution/AGENTS.md
# ---

"""
Tests for:
  1. requires_approval check in SwarmLifecycleManager._do_hatch
  2. PersistentRateLimiter graceful init in organs/D-Execution/organs/__init__.py
"""

from unittest.mock import MagicMock, patch

import pytest

from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_spore_config(requires_approval: bool = False) -> dict:
    return {
        "id": "test-spore",
        "handler_type": "cli_subprocess",
        "cli_command_template": "echo '{TASK_PROMPT}'",
        "capabilities": ["test.*"],
        "cost_class": "low",
        "default_eu_budget": 500.0,
        "hatch_timeout_s": 5,
        "env_whitelist": [],
        "requires_approval": requires_approval,
    }


def _make_mock_hatcher(handle):
    hatcher = MagicMock()
    hatcher.hatch.return_value = handle
    return hatcher


def _make_handle():
    from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState

    return WorkerHandle(
        worker_id="worker_test_abc12345",
        spore_id="test-spore",
        pid=9999,
        state=WorkerState.ACTIVE,
        eu_budget=500.0,
        eu_consumed=0.0,
        capabilities=["test.*"],
        process=None,
    )


def _make_manager(hatcher=None) -> SwarmLifecycleManager:
    """Return a SwarmLifecycleManager with a mocked spore registry and hatcher."""
    spore_registry = MagicMock()
    manager = SwarmLifecycleManager(spore_registry=spore_registry)
    if hatcher is not None:
        manager._hatcher = hatcher
    return manager


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestWorkerHatchApproval:
    """Tests for requires_approval enforcement in _do_hatch."""

    def test_worker_hatch_without_approval_required(self):
        """Normal path: requires_approval=False, hatch proceeds without ApprovalRouter."""
        handle = _make_handle()
        manager = _make_manager(hatcher=_make_mock_hatcher(handle))
        spore_config = _make_spore_config(requires_approval=False)

        with patch("importlib.import_module") as mock_import:
            result = manager._do_hatch(spore_config, "test task", 500.0)

        # importlib should NOT have been called for approval
        for call in mock_import.call_args_list:
            assert "approval_router" not in str(call)
        assert result.spore_id == "test-spore"

    def test_worker_hatch_with_approval_required_approved(self):
        """ApprovalRouter returns approved=True → hatch proceeds normally."""
        handle = _make_handle()
        manager = _make_manager(hatcher=_make_mock_hatcher(handle))
        spore_config = _make_spore_config(requires_approval=True)

        approval_result = MagicMock()
        approval_result.approved = True
        approval_result.request_id = "req-001"
        approval_result.reason = "auto-approved"

        mock_router = MagicMock()
        mock_router.request_approval.return_value = approval_result

        mock_mod = MagicMock()
        mock_mod.ApprovalRouter.return_value = mock_router

        with patch("importlib.import_module", return_value=mock_mod):
            result = manager._do_hatch(spore_config, "test task", 500.0)

        mock_router.request_approval.assert_called_once_with(
            task_id="test-spore",
            plan=spore_config,
            requester="SwarmLifecycleManager",
        )
        assert result.spore_id == "test-spore"

    def test_worker_hatch_with_approval_required_denied(self):
        """ApprovalRouter returns approved=False → PermissionError is raised."""
        handle = _make_handle()
        manager = _make_manager(hatcher=_make_mock_hatcher(handle))
        spore_config = _make_spore_config(requires_approval=True)

        approval_result = MagicMock()
        approval_result.approved = False
        approval_result.request_id = "req-002"
        approval_result.reason = "policy-blocked"

        mock_router = MagicMock()
        mock_router.request_approval.return_value = approval_result

        mock_mod = MagicMock()
        mock_mod.ApprovalRouter.return_value = mock_router

        with patch("importlib.import_module", return_value=mock_mod):
            with pytest.raises(PermissionError, match="Worker hatch denied by ApprovalRouter"):
                manager._do_hatch(spore_config, "test task", 500.0)

    def test_worker_hatch_approval_router_import_error_graceful(self):
        """ImportError from ApprovalRouter is swallowed — hatch still proceeds."""
        handle = _make_handle()
        manager = _make_manager(hatcher=_make_mock_hatcher(handle))
        spore_config = _make_spore_config(requires_approval=True)

        with patch(
            "importlib.import_module",
            side_effect=ImportError("organs.D_Governance not found"),
        ):
            result = manager._do_hatch(spore_config, "test task", 500.0)

        assert result.spore_id == "test-spore"


class TestRateLimiterInit:
    """Tests for graceful PersistentRateLimiter init in D-Execution __init__."""

    def test_rate_limiter_init_graceful_when_unavailable(self):
        """Module-level _init_rate_limiter() does not raise if D-Immunity is absent."""
        import organs.D_Execution.organs as pkg

        with patch("importlib.import_module", side_effect=ImportError("D-Immunity absent")):
            # Should not raise
            pkg._init_rate_limiter()

    def test_rate_limiter_init_calls_get_rate_limiter(self):
        """_init_rate_limiter() calls get_rate_limiter() on the PersistentRateLimiter module."""
        import organs.D_Execution.organs as pkg

        mock_rl_mod = MagicMock()

        with patch("importlib.import_module", return_value=mock_rl_mod):
            pkg._init_rate_limiter()

        mock_rl_mod.get_rate_limiter.assert_called_once()
