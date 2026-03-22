import os

from organs.D_Execution.organs.cgroup_controller import CgroupController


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
        from organs.D_Execution.organs.cgroup_controller import ProcessLevelProvider

        assert isinstance(controller.provider, ProcessLevelProvider)
