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
# Test Mcp Governance Integration ≡ Test
# 内涵 ≝ {Test, Mcp, Governance, Integration}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMcpGovernanceIntegration)}
# 功能 ⊢ {Test_Mcp, Mcp_Governance, Governance_Init}
# =============================================================================

# ---
# domain: D-Gateway
# layer: integration
# status: active
# ---
"""Integration tests: MCP governance_submit tool → ApprovalRouter → response.

Covers:
- governance_submit correctly invokes ApprovalRouter.submit_request
- The returned dict contains 'request_id', 'status', and 'message'
- Error handling when required fields cause ApprovalRouter to raise
- Error handling for completely unexpected exceptions
- Payload enrichment: workflow_type / domain / action are added to payload
- The requester field defaults to 'mcp_client' when not provided
"""


import sys
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
_ROOT = Path(__file__).resolve().parents[4]

# ---------------------------------------------------------------------------
# Import the function under test
#
# governance_submit is a FastMCP-decorated function inside server.py.
# We import the module once; the decorator wraps the function in-place
# but the underlying Python callable is still accessible as a module attribute.
# ---------------------------------------------------------------------------
from organs.D_Gateway.mcp_server.server import FORMAT_VERSION, governance_submit  # noqa: E402

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_APPROVAL_ROUTER_PATH = "organs.D_Governance.organs.approval_router.ApprovalRouter"


def _make_mock_request(
    req_id: str = "req-abc-123",
    status: str = "pending",
) -> MagicMock:
    """Return a mock ApprovalRequest with the given id and status."""
    mock_req = MagicMock()
    mock_req.id = req_id
    mock_req.status = status
    return mock_req


def _call_governance_submit(**kwargs: Any) -> dict[str, Any]:
    """Call governance_submit with sensible defaults, overridable via kwargs."""
    defaults: dict[str, Any] = {
        "workflow_type": "high_risk_action",
        "domain": "D-Memory",
        "action": "bulk_delete",
        "payload": {"target": "archive", "confirm": True},
        "requester": "test-agent",
    }
    defaults.update(kwargs)
    return governance_submit(**defaults)  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# 1. Happy path — correct invocation and response shape
# ---------------------------------------------------------------------------


class TestGovernanceSubmitHappyPath:
    def test_returns_request_id_status_message_and_format_version(self) -> None:
        """Successful submit must return the core fields plus MCP format_version."""
        mock_req = _make_mock_request("req-001", "pending")
        mock_router = MagicMock()
        mock_router.submit_request.return_value = mock_req

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()

        assert result["request_id"] == "req-001"
        assert result["status"] == "pending"
        assert result["message"] == "submitted"
        assert result["format_version"] == FORMAT_VERSION
        assert set(result) == {"request_id", "status", "message", "format_version"}

    def test_request_id_matches_router_response(self) -> None:
        """request_id in the response must equal ApprovalRequest.id."""
        unique_id = "req-unique-xyz"
        mock_req = _make_mock_request(unique_id, "pending")
        mock_router = MagicMock()
        mock_router.submit_request.return_value = mock_req

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()

        assert result["request_id"] == unique_id

    def test_status_reflects_router_response(self) -> None:
        """status in the response must equal whatever the router returns."""
        for expected_status in ("pending", "routed"):
            mock_req = _make_mock_request("req-x", expected_status)
            mock_router = MagicMock()
            mock_router.submit_request.return_value = mock_req
            with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
                result = _call_governance_submit()
            assert result["status"] == expected_status

    def test_message_field_is_submitted(self) -> None:
        mock_router = MagicMock()
        mock_router.submit_request.return_value = _make_mock_request()
        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()
        assert result.get("message") == "submitted"


# ---------------------------------------------------------------------------
# 2. Correct invocation of ApprovalRouter.submit_request
# ---------------------------------------------------------------------------


class TestApprovalRouterInvocation:
    def test_submit_request_called_exactly_once(self) -> None:
        """ApprovalRouter.submit_request must be called exactly once per tool call."""
        mock_router = MagicMock()
        mock_router.submit_request.return_value = _make_mock_request()

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            _call_governance_submit()

        mock_router.submit_request.assert_called_once()

    def test_request_type_is_workflow_type(self) -> None:
        """submit_request must receive request_type = workflow_type argument."""
        mock_router = MagicMock()
        mock_router.submit_request.return_value = _make_mock_request()

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            _call_governance_submit(workflow_type="data_access")

        kwargs = mock_router.submit_request.call_args.kwargs
        assert kwargs.get("request_type") == "data_access"

    def test_requester_is_forwarded_correctly(self) -> None:
        """The requester argument must be passed through verbatim."""
        mock_router = MagicMock()
        mock_router.submit_request.return_value = _make_mock_request()

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            _call_governance_submit(requester="supervisor-agent")

        kwargs = mock_router.submit_request.call_args.kwargs
        assert kwargs.get("requester") == "supervisor-agent"

    def test_default_requester_is_mcp_client(self) -> None:
        """When requester is not supplied, default must be 'mcp_client'."""
        mock_router = MagicMock()
        mock_router.submit_request.return_value = _make_mock_request()

        # Call without the requester kwarg to exercise the default
        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            governance_submit(
                workflow_type="low_risk",
                domain="D-Execution",
                action="restart",
                payload={},
            )

        kwargs = mock_router.submit_request.call_args.kwargs
        assert kwargs.get("requester") == "mcp_client"

    def test_enriched_payload_contains_workflow_type_domain_action(self) -> None:
        """submit_request payload must be enriched with workflow_type, domain, action
        merged alongside the caller-supplied payload keys."""
        mock_router = MagicMock()
        mock_router.submit_request.return_value = _make_mock_request()

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            _call_governance_submit(
                workflow_type="architecture_change",
                domain="D-Gateway",
                action="deploy",
                payload={"version": "2.0"},
            )

        kwargs = mock_router.submit_request.call_args.kwargs
        enriched = kwargs.get("payload", {})
        assert enriched.get("workflow_type") == "architecture_change"
        assert enriched.get("domain") == "D-Gateway"
        assert enriched.get("action") == "deploy"
        # Original caller payload must also be preserved
        assert enriched.get("version") == "2.0"


# ---------------------------------------------------------------------------
# 3. Error handling — missing / invalid fields
# ---------------------------------------------------------------------------


class TestGovernanceSubmitErrorHandling:
    def test_router_value_error_returns_error_dict(self) -> None:
        """When ApprovalRouter raises ValueError, the tool must return
        a dict with 'error' and status='failed' (not propagate the exception)."""
        mock_router = MagicMock()
        mock_router.submit_request.side_effect = ValueError("request_type must be non-empty")

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit(workflow_type="")

        assert "error" in result
        assert result.get("status") == "failed"

    def test_router_unexpected_exception_returns_error_dict(self) -> None:
        """Any unexpected exception from the router must be caught and returned
        as an error dict (never propagated to the caller)."""
        mock_router = MagicMock()
        mock_router.submit_request.side_effect = RuntimeError("database offline")

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()

        assert "error" in result
        assert result["status"] == "failed"
        assert "database offline" in result["error"]

    def test_error_message_is_string(self) -> None:
        """The 'error' value in the error dict must be a string (not an Exception)."""
        mock_router = MagicMock()
        mock_router.submit_request.side_effect = Exception("boom")

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()

        assert isinstance(result.get("error"), str)

    def test_import_error_on_approval_router_returns_error(self) -> None:
        """If ApprovalRouter cannot be imported at all, the tool must return
        an error dict rather than crash."""
        # Temporarily remove the module from sys.modules to simulate ImportError
        mod_key = "organs.D_Governance.organs.approval_router"
        original = sys.modules.pop(mod_key, None)
        # Also remove the parent packages to force re-import failure
        parent_key = "organs.D_Governance.organs"
        original_parent = sys.modules.pop(parent_key, None)

        try:
            # Re-importing governance_submit from the already-imported server
            # module: the import happens INSIDE the function body, so we patch
            # the module namespace to simulate ImportError at call time.
            with patch.dict(
                sys.modules,
                {mod_key: None},  # type: ignore[dict-item]  # None → ImportError
            ):
                result = _call_governance_submit()
        finally:
            if original is not None:
                sys.modules[mod_key] = original
            if original_parent is not None:
                sys.modules[parent_key] = original_parent

        assert "error" in result
        assert result["status"] == "failed"


# ---------------------------------------------------------------------------
# 4. Response contract invariants
# ---------------------------------------------------------------------------


class TestResponseContract:
    """Verify the shape of both success and error responses."""

    def test_success_response_has_no_error_key(self) -> None:
        mock_router = MagicMock()
        mock_router.submit_request.return_value = _make_mock_request()

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()

        assert "error" not in result

    def test_error_response_has_no_request_id_key(self) -> None:
        """On failure the response must NOT carry a request_id."""
        mock_router = MagicMock()
        mock_router.submit_request.side_effect = RuntimeError("fail")

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()

        assert "request_id" not in result

    def test_result_is_always_a_dict(self) -> None:
        """governance_submit must always return a dict, never raise."""
        mock_router = MagicMock()
        mock_router.submit_request.side_effect = Exception("crash")

        with patch(_APPROVAL_ROUTER_PATH, return_value=mock_router):
            result = _call_governance_submit()

        assert isinstance(result, dict)
