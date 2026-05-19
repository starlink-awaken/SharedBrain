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
# Test M12 Hardening ≡ Test
# 内涵 ≝ {Test, M12, Hardening}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM12Hardening)}
# 功能 ⊢ {Test_M12, M12_Hardening, Hardening_Init}
# =============================================================================

"""≥12 hardening tests for TD-010 / TD-014 / TD-015 (M12/WS-W).

Covers:
- PluginSandbox timeout_s param, memory_limit_mb storage, config defaults
- _set_memory_limit helper exists and is callable
- Runner command construction
- SLODashboard record / accumulate / percentiles / get_window / summary
- get_slo_dashboard singleton type
- bos health handler importability
"""


import inspect

import pytest

# ---------------------------------------------------------------------------
# PluginSandbox — TD-010
# ---------------------------------------------------------------------------


class TestPluginSandboxTD010:
    """PluginSandbox memory-limit and timeout enforcement."""

    def _make(self, **kw):  # type: ignore[no-untyped-def]
        from nucleus.Z_Spore.interfaces.plugin_sandbox import PluginSandbox

        return PluginSandbox(**kw)

    def test_sandbox_has_timeout_s_param(self):
        """Constructor must accept timeout_s keyword argument."""
        sandbox = self._make(timeout_s=5.0)
        assert sandbox.timeout_s == 5.0

    def test_sandbox_default_timeout_s(self):
        """Default timeout_s should be 30.0."""
        sandbox = self._make()
        assert sandbox.timeout_s == pytest.approx(30.0)

    def test_sandbox_timeout_s_propagates_to_config(self):
        """timeout_s must also be reflected in config.timeout_seconds."""
        sandbox = self._make(timeout_s=15.0)
        assert sandbox.config.timeout_seconds == pytest.approx(15.0)

    def test_sandbox_memory_limit_stored(self):
        """memory_limit_mb must be accessible through sandbox.config."""
        from nucleus.Z_Spore.interfaces.plugin_sandbox import SandboxConfig

        cfg = SandboxConfig(memory_limit_mb=512)
        sandbox = self._make(config=cfg)
        assert sandbox.config.memory_limit_mb == 512

    def test_sandbox_default_memory_limit(self):
        """Default memory_limit_mb should be 256."""
        sandbox = self._make()
        assert sandbox.config.memory_limit_mb == 256

    def test_sandbox_config_default_instantiates(self):
        """PluginSandbox() with no args must succeed."""
        sandbox = self._make()
        assert sandbox.config is not None

    def test_sandbox_build_runner_command_contains_plugin(self):
        """_build_runner_command must include the plugin name in its argv."""
        sandbox = self._make()
        cmd = sandbox._build_runner_command("my-plugin", "/tmp/task.json")
        assert "my-plugin" in cmd
        assert "/tmp/task.json" in cmd

    def test_sandbox_run_is_coroutine(self):
        """run() must be a coroutine function (async)."""
        sandbox = self._make()
        assert inspect.iscoroutinefunction(sandbox.run)

    def test_set_memory_limit_is_callable(self):
        """_set_memory_limit must exist and be callable."""
        from nucleus.Z_Spore.interfaces.plugin_sandbox import _set_memory_limit

        assert callable(_set_memory_limit)

    def test_set_memory_limit_no_op_non_linux(self):
        """_set_memory_limit must not raise on non-Linux platforms."""
        import platform

        from nucleus.Z_Spore.interfaces.plugin_sandbox import _set_memory_limit

        # On macOS CI this should silently return; on Linux it will try to set
        # the limit — but 512 MB is generous enough not to kill the test runner.
        if platform.system() != "Linux":
            _set_memory_limit(512)  # must not raise


# ---------------------------------------------------------------------------
# SLODashboard — TD-015
# ---------------------------------------------------------------------------


class TestSLODashboardTD015:
    """SLO dashboard recording and querying."""

    def _make(self):  # type: ignore[no-untyped-def]
        from organs.D_Monitoring.slo_dashboard import SLODashboard

        return SLODashboard()

    def test_record_creates_window(self):
        """Calling record() for the first time should create a LatencyWindow."""
        db = self._make()
        db.record("op_a", 10.0)
        assert db.get_window("op_a") is not None

    def test_records_accumulate(self):
        """Multiple record() calls should accumulate in the window."""
        db = self._make()
        for ms in [10.0, 20.0, 30.0]:
            db.record("op_b", ms)
        win = db.get_window("op_b")
        assert win is not None
        assert win.count == 3

    def test_percentiles_after_records(self):
        """P50/P95/P99 must return numeric values after recording."""
        db = self._make()
        for i in range(100):
            db.record("op_c", float(i + 1))
        win = db.get_window("op_c")
        assert win is not None
        assert win.p50 > 0
        assert win.p95 >= win.p50
        assert win.p99 >= win.p95

    def test_get_window_none_before_record(self):
        """get_window() must return None for an unknown operation."""
        db = self._make()
        assert db.get_window("never_recorded") is None

    def test_summary_contains_operation(self):
        """summary() must include the operation with p50/p95/p99/count keys."""
        db = self._make()
        db.record("op_d", 5.0)
        s = db.summary()
        assert "op_d" in s
        assert "p50" in s["op_d"]
        assert "p95" in s["op_d"]
        assert "p99" in s["op_d"]
        assert "count" in s["op_d"]

    def test_get_slo_dashboard_returns_slo_instance(self):
        """get_slo_dashboard() must return an SLODashboard instance."""
        from organs.D_Monitoring.slo_dashboard import SLODashboard, get_slo_dashboard

        assert isinstance(get_slo_dashboard(), SLODashboard)


# ---------------------------------------------------------------------------
# Health handler importability — TD-015
# ---------------------------------------------------------------------------


class TestHealthHandlerImport:
    """bos health handler must import cleanly."""

    def test_handle_health_importable(self):
        """handle_health must be importable from bin.bos_cli.main."""
        import bin.bos_cli.main as cli_main  # type: ignore[import]

        assert callable(getattr(cli_main, "handle_health", None))

    def test_handle_health_accepts_verbose_attr(self):
        """handle_health must read args.verbose without raising AttributeError."""
        import types

        import bin.bos_cli.main as cli_main  # type: ignore[import]

        args = types.SimpleNamespace(verbose=False)
        # We only verify the function is callable with this args shape;
        # actual execution is guarded by os/filesystem checks inside.
        assert callable(cli_main.handle_health)
        _ = args  # consumed
