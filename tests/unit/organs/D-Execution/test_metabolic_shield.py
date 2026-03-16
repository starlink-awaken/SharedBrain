import subprocess
from unittest.mock import MagicMock

from organs.D_Execution.organs.intent_particle import IntentParticle
from organs.D_Execution.organs.metabolic_monitor import MetabolicMonitor


def test_metabolic_shield_limits_process_priority():
    """验证代谢盾是否能限制进程优先级 (Nice value)。"""
    # 准备环境
    mock_ledger = MagicMock()
    monitor = MetabolicMonitor(mock_ledger)

    # 模拟一个正在运行的粒子进程
    particle = IntentParticle(intent="High CPU Task")
    # 模拟启动一个耗时子进程
    proc = subprocess.Popen(["sleep", "10"])
    particle.pid = proc.pid

    try:
        # 此时 nice 值应该是默认值 (通常是 0)
        # 执行资源盾加固
        # 注意：我们需要在 MetabolicMonitor 中新增 apply_shield 方法
        success = monitor.apply_shield(particle, cpu_limit=0.5)

        assert success is True
        # 在 Darwin/Unix 下，nice 值越高，优先级越低。
        # 我们期望 MetabolicMonitor 将其调高（例如 10）
        import psutil
        p = psutil.Process(proc.pid)
        assert p.nice() > 0
    finally:
        proc.terminate()

def test_metabolic_shield_enforcement():
    """验证当粒子消耗超过物理阈值时，是否触发强制挂起。"""
    # 待实现：模拟 CPU 激增并触发 MetabolicLock
    pass
