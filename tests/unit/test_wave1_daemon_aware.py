from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Unit tests for PRD-002 DaemonAware CLI — daemon_preflight and daemon_guard.
Tags:
  - tests
  - daemon-aware
  - prd-002
  - wave1
Authority: nucleus/Z-Core/L2-Law/test-standards.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Wave1 Daemon Aware ≡ Test
# 内涵 ≝ {Test, Wave1, Daemon, Aware}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWave1DaemonAware)}
# 功能 ⊢ {Test_Wave1, Wave1_Daemon, Daemon_Init}
# =============================================================================



# =============================================================================
# PRD-002: DaemonAware CLI — unit tests
#
# Tests:
#   1. daemon_preflight returns (False, None) when daemon is offline
#   2. daemon_preflight returns (True, float) when daemon is online (mock HTTP)
#   3. daemon_guard exits early (returns None) when offline + offline_ok=False
#   4. daemon_guard calls the wrapped function when daemon is online
#   5. daemon_guard(offline_ok=True) runs function even when offline
#   6. daemon_preflight reads BOS_API_PORT env var
#   7. daemon_preflight handles connection refused within timeout
# =============================================================================
import urllib.error
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _import_api_client():
    """Import api_client fresh (avoids cached module state issues)."""

    import bin.bos_cli.api_client as m

    return m


# ---------------------------------------------------------------------------
# Test 1: daemon_preflight offline
# ---------------------------------------------------------------------------


def test_daemon_preflight_offline_returns_false_none():
    """daemon_preflight returns (False, None) when the daemon is unreachable."""
    import bin.bos_cli.api_client as m

    with patch("urllib.request.urlopen", side_effect=OSError("connection refused")):
        result = m.daemon_preflight(timeout_s=0.1)

    assert result == (False, None)


# ---------------------------------------------------------------------------
# Test 2: daemon_preflight online (mock HTTP)
# ---------------------------------------------------------------------------


def test_daemon_preflight_online_returns_true_and_latency():
    """daemon_preflight returns (True, float) when daemon responds."""
    import bin.bos_cli.api_client as m

    mock_resp = MagicMock()
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__ = MagicMock(return_value=False)

    with patch("urllib.request.urlopen", return_value=mock_resp):
        is_online, latency = m.daemon_preflight(timeout_s=2.0)

    assert is_online is True
    assert isinstance(latency, float)
    assert latency >= 0.0


# ---------------------------------------------------------------------------
# Test 3: daemon_guard offline — returns None early
# ---------------------------------------------------------------------------


def test_daemon_guard_offline_returns_none_without_calling_fn():
    """daemon_guard should not call fn and return None when offline + offline_ok=False."""
    import bin.bos_cli.api_client as m

    called = []

    @m.daemon_guard(offline_ok=False)
    def fake_command(args):
        called.append(True)
        return "executed"

    with patch.object(m, "daemon_preflight", return_value=(False, None)):
        result = fake_command(None)

    assert result is None
    assert called == [], "Handler should NOT have been called when daemon is offline"


# ---------------------------------------------------------------------------
# Test 4: daemon_guard online — calls wrapped function
# ---------------------------------------------------------------------------


def test_daemon_guard_online_calls_wrapped_function():
    """daemon_guard calls the wrapped fn when daemon is online."""
    import bin.bos_cli.api_client as m

    @m.daemon_guard(offline_ok=False)
    def fake_command(args):
        return "executed"

    with patch.object(m, "daemon_preflight", return_value=(True, 12.3)):
        result = fake_command(object())

    assert result == "executed"


# ---------------------------------------------------------------------------
# Test 5: daemon_guard offline_ok=True runs even offline
# ---------------------------------------------------------------------------


def test_daemon_guard_offline_ok_runs_when_daemon_offline():
    """daemon_guard(offline_ok=True) calls fn even when daemon is offline."""
    import bin.bos_cli.api_client as m

    @m.daemon_guard(offline_ok=True)
    def offline_capable(args):
        return "offline_result"

    with patch.object(m, "daemon_preflight", return_value=(False, None)):
        result = offline_capable(None)

    assert result == "offline_result"


# ---------------------------------------------------------------------------
# Test 6: daemon_preflight respects BOS_API_PORT env var
# ---------------------------------------------------------------------------


def test_daemon_preflight_respects_bos_api_port_env_var(monkeypatch):
    """daemon_preflight constructs URL from BOS_API_PORT env var."""
    import bin.bos_cli.api_client as m

    monkeypatch.setenv("BOS_API_PORT", "9999")
    monkeypatch.delenv("BOS_DAEMON_URL", raising=False)

    captured_url = []

    def fake_urlopen(url, timeout=None):
        captured_url.append(url)
        raise OSError("forced offline")

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        is_online, _ = m.daemon_preflight(timeout_s=0.1)

    assert is_online is False
    assert len(captured_url) == 1
    assert "9999" in captured_url[0], f"Expected port 9999 in URL, got: {captured_url[0]}"


# ---------------------------------------------------------------------------
# Test 7: daemon_preflight handles URLError / timeout gracefully
# ---------------------------------------------------------------------------


def test_daemon_preflight_handles_url_error_gracefully():
    """daemon_preflight returns (False, None) on urllib.error.URLError."""
    import bin.bos_cli.api_client as m

    with patch(
        "urllib.request.urlopen",
        side_effect=urllib.error.URLError("timed out"),
    ):
        result = m.daemon_preflight(timeout_s=0.1)

    assert result == (False, None)


# ---------------------------------------------------------------------------
# Test 8: daemon_guard preserves wrapped function metadata
# ---------------------------------------------------------------------------


def test_daemon_guard_preserves_function_metadata():
    """daemon_guard decorator preserves __name__ and __doc__ of wrapped function."""
    import bin.bos_cli.api_client as m

    @m.daemon_guard()
    def my_unique_function(args):
        """My unique docstring."""
        return args

    assert my_unique_function.__name__ == "my_unique_function"
    assert "unique docstring" in (my_unique_function.__doc__ or "")
