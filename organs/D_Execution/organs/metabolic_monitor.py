from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import platform

import psutil

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents, ResourceShield}
# =============================================================================

"""
---
Type: Organ
Status: BETA
Version: 1.1.0
Owner: '@Architect'
Authority: organs/D-Execution/AGENTS.md
Layer: L3
Constraint: "[!!] METABOLIC_MONITOR_SETTLEMENT"
Summary: '代谢监控器 (MetabolicMonitor)：负责追踪意图粒子的生命周期，并触发能量结算与物理资源隔离。'
---
"""

_log = logging.getLogger(__name__)


class MetabolicMonitor(BaseMembrane):
    """代谢监控器 - 系统的生命体征监控与结算中心"""

    def __init__(self, energy_ledger: object) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/metabolic_monitor.py")
        self.energy_ledger = energy_ledger
        self._os_type = platform.system()

    def apply_shield(
        self, particle: IntentParticle, cpu_limit: float = 1.0, mem_limit_mb: float | None = None
    ) -> bool:
        """
        为指定的粒子进程实装物理资源盾 (Resource Shield)。 (RFC-019/031 Aligned)

        Args:
            particle: 包含 PID 的意图粒子
            cpu_limit: CPU 占用上限 (0.0 - 1.0)
            mem_limit_mb: 内存占用上限 (MB)

        Returns:
            是否成功实装
        """
        pid = getattr(particle, "pid", None)
        if not pid:
            _log.debug(
                f"[MetabolicMonitor] No PID found for particle {particle.id}, skipping shield."
            )
            return False

        try:
            p = psutil.Process(pid)

            # 1. 跨平台优先级调整 (Nice)
            # 在资源受限时，优先调低后台 Swarm 任务的优先级
            if self._os_type in ("Darwin", "Linux"):
                try:
                    # 将 nice 值设为 10 (低优先级)
                    p.nice(10)
                    _log.info(f"🛡️ [MetabolicMonitor] Applied Nice Shield to PID {pid}")
                except psutil.AccessDenied:
                    _log.warning(
                        f"⚠️ [MetabolicMonitor] Insufficient permissions to set nice value for PID {pid}"
                    )

            # 2. Linux 特有：Cgroups 隔离 (RFC-019/031)
            if self._os_type == "Linux":
                # 获取预定义的限制，如果未传入则尝试从 particle 元数据获取
                mem_limit = mem_limit_mb or particle.metadata.get("resource_limits", {}).get(
                    "mem_mb"
                )
                self._apply_linux_cgroup(pid, cpu_limit, mem_limit)

            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, PermissionError) as e:
            _log.warning(f"❌ [MetabolicMonitor] Failed to apply shield to PID {pid}: {e}")
            return False

    def _apply_linux_cgroup(self, pid: int, cpu_limit: float, mem_limit_mb: float | None) -> None:
        """[RFC-019/031] 尝试通过 Linux cgroups v2 施加硬隔离。"""
        try:
            # 假定系统使用 cgroup v2，并且有适当权限写入一个特定目录
            cgroup_base = "/sys/fs/cgroup/sharedbrain"

            # 如果不存在基础目录，尝试创建
            if not os.path.exists(cgroup_base):
                try:
                    os.makedirs(cgroup_base, exist_ok=True)
                except (OSError, PermissionError):
                    _log.debug(
                        f"[MetabolicMonitor] Cannot create cgroup base {cgroup_base}. Skipping hard isolation."
                    )
                    return

            cgroup_path = os.path.join(cgroup_base, f"particle_{pid}")
            os.makedirs(cgroup_path, exist_ok=True)

            # 将 PID 加入该 cgroup
            with open(os.path.join(cgroup_path, "cgroup.procs"), "w") as f:
                f.write(str(pid))

            # 限制 CPU 使用率 (e.g., 50% = 50000 100000)
            quota = int(cpu_limit * 100000)
            with open(os.path.join(cgroup_path, "cpu.max"), "w") as f:
                f.write(f"{quota} 100000")

            # [RFC-031] 限制内存使用率 (RSS)
            if mem_limit_mb:
                limit_bytes = int(mem_limit_mb * 1024 * 1024)
                with open(os.path.join(cgroup_path, "memory.max"), "w") as f:
                    f.write(str(limit_bytes))

            _log.info(
                f"🛡️ [MetabolicMonitor] Applied cgroups hard shield to PID {pid} (cpu={cpu_limit}, mem={mem_limit_mb}MB)"
            )
        except (OSError, PermissionError) as e:
            _log.warning(f"⚠️ [MetabolicMonitor] Failed to apply cgroup limit to PID {pid}: {e}")

    def settle(self, particle: IntentParticle) -> bool:
        """
        对已完成或已排泄的粒子进行能量结算。
        """
        if not particle.assigned_role:
            return False

        try:
            # [Evolution V2] 优先使用真实 Usage 扣费 (Surgery 6.2)
            if particle.usage:
                self.energy_ledger.deduct_usage(
                    agent_id=particle.assigned_role,
                    operation="INTENT_EXECUTION",
                    ref_id=particle.id,
                    usage=particle.usage,
                )
            else:
                # 兜底：使用预估扣费 (Legacy deduct_eu)
                self.energy_ledger.deduct_eu(
                    agent_id=particle.assigned_role,
                    operation="INTENT_EXECUTION",
                    ref_id=particle.id,
                )

            # 2. 如果合成成功，给予价值奖励 (Nectar)
            if particle.stage == MetabolicStage.SYNTHESIZED:
                self.energy_ledger.credit_eu(
                    amount=particle.expected_nectar, memo=f"Nectar for {particle.id}"
                )

            return True
        except (TypeError, ValueError, AttributeError) as e:
            _log.info(f"⚠️ [MetabolicMonitor] Settlement failed for {particle.id}: {e}")
            return False

    def validate_internal_state(self) -> bool:
        return self.energy_ledger is not None
