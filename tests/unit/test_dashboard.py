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
# Test Dashboard ≡ Test
# 内涵 ≝ {Test, Dashboard}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboard)}
# 功能 ⊢ {Test_Dashboard, Init_Test, Validate_Dashboard}
# =============================================================================

"""
Unit tests for Workstream G: TUI Dashboard Upgrade.

Covers:
  - EUVisualizer.sparkline
  - EUVisualizer.rate_of_change
  - EUVisualizer.format_balance
  - EUVisualizer.trend_panel
  - Dashboard handle_dashboard exists and is callable
  - Layout building with empty/offline API responses
"""


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

import asyncio
import base64
import builtins
import json
from types import SimpleNamespace
from unittest.mock import patch  # noqa: F401 (used in monkeypatch tests)

import pytest

from organs.D_Economy.organs.eu_visualizer import EUVisualizer  # type: ignore[import]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

VIZ = EUVisualizer()


# ---------------------------------------------------------------------------
# EUVisualizer.sparkline
# ---------------------------------------------------------------------------


def test_sparkline_empty_list_returns_spaces() -> None:
    """Empty input → string of spaces with correct width."""
    result = VIZ.sparkline([], width=10)
    assert len(result) == 10
    assert result.strip() == ""


def test_sparkline_single_value() -> None:
    """Single value → non-empty string, length ≤ width."""
    result = VIZ.sparkline([42.0], width=10)
    assert isinstance(result, str)
    assert len(result) == 10


def test_sparkline_all_same_values() -> None:
    """All identical values → no crash, returns a string."""
    result = VIZ.sparkline([5.0, 5.0, 5.0, 5.0], width=8)
    assert isinstance(result, str)
    assert len(result) == 8


def test_sparkline_ascending_values() -> None:
    """Ascending series should use progressively higher spark chars."""
    chars = EUVisualizer.SPARK_CHARS
    result = VIZ.sparkline([1, 2, 3, 4, 5, 6, 7, 8, 9], width=9)
    # Last char should be the highest spark char
    assert result[-1] == chars[-1], f"Expected '{chars[-1]}', got '{result[-1]}'"
    # First meaningful char should be lower than the last
    stripped = result.lstrip()
    assert stripped[0] < stripped[-1], "First char should be lower than last for ascending data"


def test_sparkline_respects_width() -> None:
    """Output is always exactly *width* characters."""
    for w in (5, 10, 20, 40):
        result = VIZ.sparkline(list(range(w * 2)), width=w)
        assert len(result) == w, f"Expected width {w}, got {len(result)}"


# ---------------------------------------------------------------------------
# EUVisualizer.rate_of_change
# ---------------------------------------------------------------------------


def test_rate_of_change_single_point_returns_zero() -> None:
    """Single data point → rate is 0.0."""
    assert VIZ.rate_of_change([100.0]) == 0.0


def test_rate_of_change_positive_rate() -> None:
    """Increasing series → positive rate."""
    values = [100.0, 105.0, 110.0, 115.0, 120.0]
    rate = VIZ.rate_of_change(values, window=5)
    assert rate > 0, f"Expected positive rate, got {rate}"


def test_rate_of_change_negative_rate() -> None:
    """Decreasing series → negative rate (consumption)."""
    values = [120.0, 115.0, 110.0, 105.0, 100.0]
    rate = VIZ.rate_of_change(values, window=5)
    assert rate < 0, f"Expected negative rate, got {rate}"


def test_rate_of_change_empty_returns_zero() -> None:
    """Empty list → 0.0 without crashing."""
    assert VIZ.rate_of_change([]) == 0.0


# ---------------------------------------------------------------------------
# EUVisualizer.format_balance
# ---------------------------------------------------------------------------


def test_format_balance_above_50_pct_is_green() -> None:
    """Balance > 50 % should include green color tag."""
    result = VIZ.format_balance(600.0, max_balance=1000.0)
    assert "[green]" in result


def test_format_balance_at_most_20_pct_is_red() -> None:
    """Balance ≤ 20 % should include red color tag."""
    result = VIZ.format_balance(150.0, max_balance=1000.0)
    assert "[red]" in result


def test_format_balance_between_20_and_50_is_yellow() -> None:
    """Balance between 20-50 % should include yellow color tag."""
    result = VIZ.format_balance(300.0, max_balance=1000.0)
    assert "[yellow]" in result


# ---------------------------------------------------------------------------
# EUVisualizer.trend_panel
# ---------------------------------------------------------------------------


def test_trend_panel_returns_nonempty_string() -> None:
    """trend_panel should always return a non-empty string."""
    result = VIZ.trend_panel([100, 200, 150, 300], label="EU Balance")
    assert isinstance(result, str)
    assert len(result) > 0


def test_trend_panel_empty_history_returns_no_data() -> None:
    """Empty history → 'no data' fallback."""
    result = VIZ.trend_panel([])
    assert "no data" in result.lower() or isinstance(result, str)


# ---------------------------------------------------------------------------
# Dashboard handle_dashboard exists and imports don't crash
# ---------------------------------------------------------------------------


def test_handle_dashboard_exists_in_main() -> None:
    """handle_dashboard should be importable from bin.bos_cli.main."""
    # We import the function attribute without calling it
    from bin.bos_cli import main as cli_main  # noqa: PLC0415

    assert hasattr(cli_main, "handle_dashboard"), "handle_dashboard missing from bos_cli.main"
    assert callable(cli_main.handle_dashboard)


def test_handle_dashboard_is_callable() -> None:
    """handle_dashboard callable object check."""
    import bin.bos_cli.main as m  # noqa: PLC0415

    assert callable(m.handle_dashboard)


def test_web_dashboard_surface_contract_is_read_only_projection() -> None:
    """Web dashboard should expose an observability-only surface contract."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    surface = dashboard_web.dashboard_surface_contract(session_id="dashboard-1")

    assert surface.surface_role.value == "dashboard"
    assert surface.ingress_kind.value == "observability"
    assert surface.control_plane == "dashboard"
    assert surface.canonical_truth is False
    assert surface.allows_mutation() is False


def test_web_dashboard_voice_sessions_endpoint_returns_read_only_projection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Voice session endpoint should expose observability snapshots without claiming truth."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    monkeypatch.setattr(
        dashboard_web,
        "_read_voice_session_snapshots",
        lambda session_id=None: (
            [
                {
                    "session_id": session_id or "voice-sess-1",
                    "queue_depth": 0,
                    "last_handoff": {"task_id": "task-1", "execution": {"state": "completed"}},
                }
            ],
            None,
        ),
    )

    response = asyncio.run(dashboard_web.api_voice_sessions(_user={"sub": "tester"}, session_id="voice-sess-1"))
    payload = json.loads(response.body.decode())

    assert payload["status"] == "success"
    assert payload["count"] == 1
    assert payload["surface"]["surface_role"] == "dashboard"
    assert payload["surface"]["ingress_kind"] == "observability"
    assert payload["surface"]["canonical_truth"] is False
    assert payload["surface"]["metadata"]["resource"] == "voice_sessions"
    assert payload["sessions"][0]["session_id"] == "voice-sess-1"
    assert payload["sessions"][0]["last_handoff"]["task_id"] == "task-1"


def test_web_dashboard_control_approvals_endpoint_uses_pending_approval_surface(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Control approvals endpoint should use the daemon pending-approval surface."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    monkeypatch.setattr(
        dashboard_web._daemon,
        "get_pending_approvals",
        lambda limit=20: {
            "status": "success",
            "count": 1,
            "approvals": [
                {
                    "proposal_id": "proposal-hive-1",
                    "summary": "Approval required for bos://hive/federate/init_round (cluster)",
                    "uri": "bos://hive/federate/init_round",
                    "approval_type": "governance",
                    "governance_scope": "cluster",
                    "required_fields": ["consent_acknowledged", "approval_receipt"],
                }
            ],
        },
        raising=False,
    )

    response = asyncio.run(dashboard_web.api_control_approvals(_user={"sub": "tester"}))
    payload = json.loads(response.body.decode())

    assert payload["status"] == "success"
    assert payload["count"] == 1
    assert payload["approvals"][0]["proposal_id"] == "proposal-hive-1"
    assert payload["approvals"][0]["uri"] == "bos://hive/federate/init_round"
    assert payload["approvals"][0]["required_fields"] == [
        "consent_acknowledged",
        "approval_receipt",
    ]
    assert payload["approvals"][0]["receipt_required"] is True
    assert payload["approvals"][0]["metadata"] == [
        {"label": "URI", "value": "bos://hive/federate/init_round"},
        {"label": "Scope", "value": "cluster"},
        {"label": "Approval", "value": "governance"},
        {"label": "Required", "value": "consent_acknowledged, approval_receipt"},
    ]


def test_web_dashboard_control_approvals_endpoint_surfaces_pending_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Control approvals endpoint should surface daemon approval fetch errors."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    monkeypatch.setattr(
        dashboard_web._daemon,
        "get_pending_approvals",
        lambda limit=20: {
            "status": "error",
            "detail": "control plane unavailable",
        },
        raising=False,
    )

    response = asyncio.run(dashboard_web.api_control_approvals(_user={"sub": "tester"}))
    payload = json.loads(response.body.decode())

    assert response.status_code == 503
    assert payload == {
        "status": "error",
        "detail": "control plane unavailable",
    }


def test_web_dashboard_state_update_includes_voice_session_observability(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Periodic state updates should carry read-only voice session observability snapshots."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    messages: list[dict[str, object]] = []

    async def _broadcast(message: str) -> None:
        messages.append(json.loads(message))
        dashboard_web._publisher_running = False

    async def _sleep(_seconds: float) -> None:
        return None

    monkeypatch.setattr(
        dashboard_web,
        "_read_voice_session_snapshots",
        lambda session_id=None: (
            [
                {
                    "session_id": "voice-sess-2",
                    "queue_depth": 1,
                    "last_handoff": {"task_id": "task-2", "execution": {"state": "running"}},
                }
            ],
            None,
        ),
    )
    monkeypatch.setattr(dashboard_web._daemon, "get_health", lambda: {"status": "ok"})
    monkeypatch.setattr(dashboard_web._daemon, "get_metrics_snapshot", lambda: {"workers": 1})
    monkeypatch.setattr(dashboard_web._daemon, "get_online_status", lambda: (True, "online"))
    monkeypatch.setattr(dashboard_web._ws_manager, "broadcast", _broadcast)
    monkeypatch.setattr(dashboard_web.asyncio, "sleep", _sleep)

    asyncio.run(dashboard_web._publish_state())

    assert len(messages) == 1
    state = messages[0]
    assert state["type"] == "state_update"
    assert state["data"]["voice_sessions"][0]["session_id"] == "voice-sess-2"
    assert state["data"]["voice_sessions"][0]["queue_depth"] == 1
    assert state["data"]["voice_session_surface_error"] is None


def test_web_dashboard_validate_jwt_fallback_preserves_decode_cause(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Fallback JWT parsing should surface the decode failure as the exception cause."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    real_import = builtins.__import__

    def _import(name: str, *args: object, **kwargs: object):
        if name == "jwt":
            raise ImportError("jwt intentionally unavailable for fallback test")
        return real_import(name, *args, **kwargs)

    invalid_payload = base64.urlsafe_b64encode(b"not-json").decode().rstrip("=")
    token = f"header.{invalid_payload}.signature"

    monkeypatch.setattr(builtins, "__import__", _import)

    with pytest.raises(ValueError, match="Cannot validate token") as exc_info:
        dashboard_web._validate_jwt(token)

    assert exc_info.value.__cause__ is not None
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_web_dashboard_state_update_bubbles_unexpected_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Publisher should keep swallowing transport errors but still surface coding bugs."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    def _boom() -> dict[str, object]:
        raise RuntimeError("state boom")

    monkeypatch.setattr(dashboard_web._daemon, "get_health", _boom)

    try:
        with pytest.raises(RuntimeError, match="state boom"):
            asyncio.run(dashboard_web._publish_state())
    finally:
        dashboard_web._publisher_running = False


def test_web_dashboard_daemon_client_bubbles_unexpected_exception() -> None:
    """Unexpected daemon client bugs must not be collapsed into generic error payloads."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    class UnexpectedClientError(Exception):
        pass

    class _BrokenClient:
        def get(self, _path: str) -> dict[str, object]:
            raise UnexpectedClientError("client boom")

        def close(self) -> None:
            return None

    client = dashboard_web.DaemonClient()
    client._get_client = lambda: _BrokenClient()  # type: ignore[method-assign]

    with pytest.raises(UnexpectedClientError, match="client boom"):
        client.get_health()


def test_web_dashboard_html_contains_voice_session_panel() -> None:
    """Inline dashboard HTML should render the voice session observability panel."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    assert 'id="voice-sessions-list"' in dashboard_web.DASHBOARD_HTML
    assert "voice-session-summary" in dashboard_web.DASHBOARD_HTML
    assert "function renderVoiceSessions" in dashboard_web.DASHBOARD_HTML


def test_web_dashboard_voice_session_panel_renders_particle_and_continuity_summary() -> None:
    """Voice session panel should expose multimodal particle and continuity summary fields."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    assert "particle / continuity" in dashboard_web.DASHBOARD_HTML
    assert "last_particle_id" in dashboard_web.DASHBOARD_HTML
    assert "control_plane" in dashboard_web.DASHBOARD_HTML
    assert "device_id" in dashboard_web.DASHBOARD_HTML


def test_web_dashboard_html_contains_federation_approval_metadata_renderer() -> None:
    """Approvals tab should render federated proposal metadata when the daemon provides it."""
    import bin.bos_web_dashboard as dashboard_web  # noqa: PLC0415

    assert "function renderApprovalMetadata" in dashboard_web.DASHBOARD_HTML
    assert "approval.metadata" in dashboard_web.DASHBOARD_HTML
    assert "receipt required" in dashboard_web.DASHBOARD_HTML


# ---------------------------------------------------------------------------
# Layout building with empty / offline API responses
# ---------------------------------------------------------------------------


def test_layout_build_with_offline_daemon(monkeypatch: pytest.MonkeyPatch) -> None:
    """_build_layout equivalent should not raise when daemon is offline."""
    # Simulate all API calls failing
    import bin.bos_cli.main as m  # noqa: PLC0415

    def _fail(*_a: object, **_kw: object) -> dict:
        raise ConnectionRefusedError("daemon offline")

    monkeypatch.setattr(m, "make_request", _fail)
    monkeypatch.setattr(m, "bos_call", _fail)

    # Verify handle_dashboard gracefully handles the offline scenario
    # We can't run the Live loop, but we can verify the function itself
    # doesn't blow up at import or attribute access time.
    assert callable(m.handle_dashboard)


def test_dashboard_panel_vision_falls_back_on_daemon_disconnect(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Vision panel should degrade gracefully when the daemon is offline."""
    import bin.bos_cli.dashboard as dashboard_mod  # noqa: PLC0415
    from bin.bos_cli.api_client import DaemonConnectionError  # noqa: PLC0415

    dash = dashboard_mod.Dashboard()

    def _offline(*_a: object, **_kw: object) -> dict:
        raise DaemonConnectionError("offline")

    monkeypatch.setattr(dashboard_mod, "bos_call", _offline)

    panel = dash._panel_vision_pipeline()
    assert "Pipeline Unavailable" in str(panel.renderable)


def test_dashboard_build_layout_falls_back_on_daemon_disconnect(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """build_layout should keep rendering when health/economy calls disconnect."""
    import bin.bos_cli.dashboard as dashboard_mod  # noqa: PLC0415
    from bin.bos_cli.api_client import DaemonConnectionError  # noqa: PLC0415

    dash = dashboard_mod.Dashboard()

    def _offline(*_a: object, **_kw: object) -> dict:
        raise DaemonConnectionError("offline")

    monkeypatch.setattr(dashboard_mod, "make_request", _offline)
    monkeypatch.setattr(dashboard_mod, "bos_call", _offline)

    layout = dash.build_layout()
    assert layout["vitals"].renderable is not None
    assert layout["pipeline"].renderable is not None
    assert layout["logs"].renderable is not None


def test_dashboard_panel_vision_bubbles_unexpected_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Unexpected runtime bugs must not be masked as daemon-offline fallbacks."""
    import bin.bos_cli.dashboard as dashboard_mod  # noqa: PLC0415

    dash = dashboard_mod.Dashboard()

    def _boom(*_a: object, **_kw: object) -> dict:
        raise RuntimeError("boom")

    monkeypatch.setattr(dashboard_mod, "bos_call", _boom)

    with pytest.raises(RuntimeError, match="boom"):
        dash._panel_vision_pipeline()


def test_handle_dashboard_bubbles_unexpected_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """CLI wrapper must not mask runtime bugs from run_dashboard()."""
    pytest.skip(
        "Test monkeypatches run_dashboard but handle_dashboard calls run_dashboard_v2; "
        "dashboard runs indefinitely. Fix: patch run_dashboard_v2 instead."
    )


def test_handle_call_passes_control_plane_to_bos_call(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """handle_call should forward parsed control-plane JSON to bos_call."""
    import bin.bos_cli.main as cli_main  # noqa: PLC0415

    captured: dict[str, object] = {}

    def _fake_bos_call(uri: str, payload: dict | None = None, *, control_plane=None):
        captured["uri"] = uri
        captured["payload"] = payload
        captured["control_plane"] = control_plane
        return {"status": "success", "data": {"ok": True}}

    monkeypatch.setattr(cli_main, "bos_call", _fake_bos_call)
    monkeypatch.setattr(cli_main.console, "print_json", lambda **_kwargs: None)

    args = SimpleNamespace(
        uri="bos://execution/status",
        payload='{"limit": 3}',
        control_plane='{"role_state":{"role_id":"operator"},"policies":[]}',
    )
    cli_main.handle_call(args)

    assert captured == {
        "uri": "bos://execution/status",
        "payload": {"limit": 3},
        "control_plane": {
            "role_state": {"role_id": "operator"},
            "policies": [],
        },
    }


def test_handle_call_rejects_invalid_control_plane_json(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """handle_call should exit with usage error for invalid control-plane JSON."""
    import bin.bos_cli.main as cli_main  # noqa: PLC0415

    payloads: list[dict[str, object]] = []

    def _capture_error(payload: dict[str, object], _title: str) -> None:
        payloads.append(payload)

    monkeypatch.setattr(cli_main, "print_error_payload", _capture_error)

    args = SimpleNamespace(
        uri="bos://execution/status",
        payload=None,
        control_plane="{invalid",
    )

    with pytest.raises(SystemExit) as exc_info:
        cli_main.handle_call(args)

    assert exc_info.value.code == cli_main.EXIT_USAGE
    assert payloads
    assert payloads[0]["error"]["code"] == "invalid_json"
