"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Domain: D-Immunity
Layer: L3
Summary: Unit tests for RuntimeCallTracker — per-agent sliding-window call frequency tracker.
---
"""
from __future__ import annotations

import importlib.util
import time
from importlib import import_module
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

# ---------------------------------------------------------------------------
# Import the module under test
# ---------------------------------------------------------------------------
import organs.D_Immunity.organs.runtime_call_tracker as rct
from organs.D_Immunity.organs.runtime_call_tracker import (
    CallRecord,
    RuntimeCallTracker,
    get_tracker,
    membrane_hook,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _reset_singleton() -> None:
    """Reset the module-level singleton between tests."""
    rct._INSTANCE = None


def _make_tracker() -> RuntimeCallTracker:
    """Return a *fresh* tracker (not the global singleton)."""
    return RuntimeCallTracker()


def _inject_calls(
    tracker: RuntimeCallTracker,
    agent_id: str,
    count: int,
    *,
    organ_name: str = "test_organ",
    operation: str = "op",
    timestamp_offset: float = 0.0,
) -> None:
    """Directly inject *count* CallRecord objects into *tracker* for testing."""
    now = time.monotonic() + timestamp_offset
    with tracker._lock:
        if agent_id not in tracker._windows:
            tracker._windows[agent_id] = __import__("collections").deque(
                maxlen=tracker._DEQUE_MAXLEN
            )
        for _ in range(count):
            tracker._windows[agent_id].append(
                CallRecord(
                    organ_name=organ_name,
                    agent_id=agent_id,
                    operation=operation,
                    timestamp=now,
                )
            )


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def reset_singleton():
    """Ensure the module-level singleton is reset before and after every test."""
    _reset_singleton()
    yield
    _reset_singleton()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestSingleton:
    def test_singleton_pattern(self):
        """get_tracker() must return the same instance on repeated calls."""
        t1 = get_tracker()
        t2 = get_tracker()
        assert t1 is t2, "get_tracker() must return the same singleton instance"

    def test_singleton_is_runtime_call_tracker(self):
        """The singleton must be a RuntimeCallTracker instance."""
        assert isinstance(get_tracker(), RuntimeCallTracker)


class TestRecord:
    def test_record_stores_call(self):
        """After record(), get_call_rate() must be > 0."""
        t = _make_tracker()
        t.record("organ_A", "agent-1", "read")
        rate = t.get_call_rate("agent-1")
        assert rate > 0.0, f"Expected rate > 0.0, got {rate}"

    def test_record_increments_call_count(self):
        """Recording N calls shows N calls in stats."""
        t = _make_tracker()
        for _ in range(5):
            t.record("organ_A", "agent-2", "write")
        stats = t.get_stats()
        assert stats["agent-2"]["call_count"] == 5


class TestCallRate:
    def test_call_rate_empty_agent(self):
        """Unknown agent should return 0.0 without error."""
        t = _make_tracker()
        rate = t.get_call_rate("never-seen-agent")
        assert rate == 0.0

    def test_call_rate_respects_window(self):
        """Only calls within window_seconds should be counted."""
        t = _make_tracker()
        # Inject old calls (outside 30-second window)
        _inject_calls(t, "agent-w", count=50, timestamp_offset=-60)
        # Inject recent calls (inside 30-second window)
        _inject_calls(t, "agent-w", count=10, timestamp_offset=0)

        rate = t.get_call_rate("agent-w", window_seconds=30)
        # 10 calls in 30 s → 20 calls/min
        assert rate == pytest.approx(20.0, rel=0.1), (
            f"Expected ~20.0 calls/min, got {rate}"
        )

    def test_call_rate_normalised_to_per_minute(self):
        """Rate should scale correctly with different window sizes."""
        t = _make_tracker()
        # 60 calls right now in a 60-second window → exactly 60 CPM
        _inject_calls(t, "agent-n", count=60, timestamp_offset=0)
        rate = t.get_call_rate("agent-n", window_seconds=60)
        assert rate == pytest.approx(60.0, rel=0.05)


class TestAnomalyDetection:
    def test_check_anomaly_ok_level(self):
        """A handful of calls should yield 'OK'."""
        t = _make_tracker()
        _inject_calls(t, "agent-ok", count=5)
        level, rate = t.check_anomaly("agent-ok")
        assert level == "OK"
        assert rate < RuntimeCallTracker.CALL_RATE_WARN

    def test_check_anomaly_warn_level(self):
        """Calls at WARN threshold should yield 'WARN'."""
        t = _make_tracker()
        # Inject exactly CALL_RATE_WARN calls (rate = CALL_RATE_WARN CPM at 60s window)
        warn_count = int(RuntimeCallTracker.CALL_RATE_WARN)
        _inject_calls(t, "agent-warn", count=warn_count)
        level, rate = t.check_anomaly("agent-warn")
        assert level in ("WARN", "BLOCK"), f"Expected WARN or BLOCK, got {level}"

    def test_check_anomaly_block_level(self):
        """Calls at BLOCK threshold should yield 'BLOCK'."""
        t = _make_tracker()
        block_count = int(RuntimeCallTracker.CALL_RATE_BLOCK)
        _inject_calls(t, "agent-blk", count=block_count)
        with patch.object(t, "_trigger_freeze") as mock_freeze:
            level, rate = t.check_anomaly("agent-blk")
        assert level == "BLOCK", f"Expected BLOCK, got {level}"
        mock_freeze.assert_called_once_with("agent-blk")

    def test_check_anomaly_block_calls_trigger_freeze(self):
        """At BLOCK level, _trigger_freeze() must be invoked."""
        t = _make_tracker()
        _inject_calls(t, "agent-freeze", count=int(RuntimeCallTracker.CALL_RATE_BLOCK))
        with patch.object(t, "_trigger_freeze") as mock_freeze:
            t.check_anomaly("agent-freeze")
        mock_freeze.assert_called_once_with("agent-freeze")


class TestTriggerFreeze:
    def test_trigger_freeze_no_crash_on_import_error(self):
        """_trigger_freeze() must not raise even when ImmunityGuard is unavailable."""
        t = _make_tracker()
        with patch.dict("sys.modules", {"organs.D_Immunity.organs.immunity_guard": None}):
            # Should complete silently
            try:
                t._trigger_freeze("agent-no-guard")
            except Exception as exc:  # noqa: BLE001
                pytest.fail(f"_trigger_freeze raised unexpectedly: {exc}")

    def test_trigger_freeze_handles_exception_gracefully(self):
        """_trigger_freeze() must swallow arbitrary exceptions from ImmunityGuard."""
        t = _make_tracker()
        mock_guard_module = MagicMock()
        mock_guard_module.ImmunityGuard.return_value._freeze_agent.side_effect = RuntimeError(
            "DB unavailable"
        )
        with patch.dict(
            "sys.modules",
            {"organs.D_Immunity.organs.immunity_guard": mock_guard_module},
        ):
            try:
                t._trigger_freeze("agent-err")
            except Exception as exc:  # noqa: BLE001
                pytest.fail(f"_trigger_freeze raised unexpectedly: {exc}")


class TestGetStats:
    def test_get_stats_returns_all_agents(self):
        """get_stats() must include every agent that has been recorded."""
        t = _make_tracker()
        agents = ["alpha", "beta", "gamma"]
        for ag in agents:
            t.record("organ_X", ag, "ping")
        stats = t.get_stats()
        for ag in agents:
            assert ag in stats, f"Agent '{ag}' missing from stats"

    def test_get_stats_structure(self):
        """Each agent entry must have rate, call_count, and anomaly_level keys."""
        t = _make_tracker()
        t.record("organ_X", "delta", "op")
        stats = t.get_stats()
        entry = stats["delta"]
        assert "rate" in entry
        assert "call_count" in entry
        assert "anomaly_level" in entry


class TestResetAgent:
    def test_reset_agent_clears_history(self):
        """After reset_agent(), call rate must drop to 0."""
        t = _make_tracker()
        _inject_calls(t, "agent-reset", count=20)
        assert t.get_call_rate("agent-reset") > 0
        t.reset_agent("agent-reset")
        assert t.get_call_rate("agent-reset") == 0.0

    def test_reset_agent_unknown_is_noop(self):
        """reset_agent() on an unknown agent must not raise."""
        t = _make_tracker()
        try:
            t.reset_agent("ghost-agent")
        except Exception as exc:  # noqa: BLE001
            pytest.fail(f"reset_agent on unknown agent raised: {exc}")


class TestMembraneHook:
    def test_membrane_hook_never_raises(self):
        """membrane_hook() must not propagate any exception."""
        # Corrupt the singleton so record() would normally fail
        rct._INSTANCE = object()  # type: ignore[assignment]
        try:
            membrane_hook("organ", "agent", "op")
        except Exception as exc:  # noqa: BLE001
            pytest.fail(f"membrane_hook raised: {exc}")

    def test_membrane_hook_records_call(self):
        """membrane_hook() must actually record the call via the singleton."""
        membrane_hook("org", "hook-agent", "do_thing")
        rate = get_tracker().get_call_rate("hook-agent")
        assert rate > 0.0, "membrane_hook should have recorded a call"


class TestMultipleAgentsIndependence:
    def test_multiple_agents_independent(self):
        """Calls for agent A must not affect agent B's stats."""
        t = _make_tracker()
        _inject_calls(t, "agent-A", count=int(RuntimeCallTracker.CALL_RATE_WARN))
        # agent-B has zero calls
        rate_b = t.get_call_rate("agent-B")
        assert rate_b == 0.0, (
            f"agent-B should have rate 0.0 but got {rate_b}"
        )

    def test_agents_have_separate_deques(self):
        """Two agents must use independent sliding windows."""
        t = _make_tracker()
        _inject_calls(t, "solo-A", count=10)
        _inject_calls(t, "solo-B", count=50)
        rate_a = t.get_call_rate("solo-A")
        rate_b = t.get_call_rate("solo-B")
        assert rate_b > rate_a, "solo-B should have a higher rate than solo-A"


class TestValidateInternalState:
    def test_validate_internal_state_returns_true(self):
        t = _make_tracker()
        assert t.validate_internal_state() is True
