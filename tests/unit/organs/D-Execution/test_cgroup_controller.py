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
# Test Cgroup Controller ≡ Test
# 内涵 ≝ {Test, Cgroup, Controller}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestCgroupController)}
# 功能 ⊢ {Test_Cgroup, Cgroup_Controller, Controller_Init}
# =============================================================================

import io
import logging
import os

from organs.D_Execution.organs.cgroup_controller import (
    CgroupController,
    LinuxCgroupProvider,
    ProcessLevelProvider,
)


def test_cgroup_controller_telemetry():
    controller = CgroupController()

    # Enforce some limits (will use fallback on non-Linux)
    controller.enforce_isolation(cpu_weight=50, mem_limit=1024 * 1024 * 100)

    telemetry = controller.get_telemetry()
    assert "cpu_usage" in telemetry
    assert "mem_usage" in telemetry

    # Memory should be greater than 0 if psutil is available
    if telemetry["mem_usage"] > 0:
        assert isinstance(telemetry["mem_usage"], int)
        assert isinstance(telemetry["cpu_usage"], (float, int))


def test_cgroup_controller_provider_selection():
    import platform

    controller = CgroupController()

    if platform.system() == "Linux" and os.path.exists("/sys/fs/cgroup"):
        from organs.D_Execution.organs.cgroup_controller import LinuxCgroupProvider

        assert isinstance(controller.provider, LinuxCgroupProvider)
    else:
        assert isinstance(controller.provider, ProcessLevelProvider)


def test_linux_cgroup_provider_usage_logs_invalid_telemetry(
    monkeypatch, caplog
):
    monkeypatch.setattr(
        "organs.D_Execution.organs.cgroup_controller.platform.system",
        lambda: "Linux",
    )
    monkeypatch.setattr(
        "organs.D_Execution.organs.cgroup_controller.os.makedirs",
        lambda *_args, **_kwargs: None,
    )
    monkeypatch.setattr(LinuxCgroupProvider, "CGROUP_ROOT", "/virtual/cgroup")

    def fake_open(path, *_args, **_kwargs):
        assert path.endswith("memory.current")
        return io.StringIO("not-a-number")

    monkeypatch.setattr("builtins.open", fake_open)

    provider = LinuxCgroupProvider()

    with caplog.at_level(logging.WARNING):
        usage = provider.get_usage()

    assert usage == {"cpu_usage": 0.0, "mem_usage": 0}
    assert "Invalid cgroup memory telemetry" in caplog.text
