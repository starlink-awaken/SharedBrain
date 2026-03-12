from __future__ import annotations

import logging
from typing import Any

# mypy: disable-error-code=no-redef

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as _BaseMembrane
except ImportError:
    class _BaseMembrane(BaseMembrane):
        def __init__(self, metadata_path: str = "unknown", **kwargs: Any) -> None:
            super().__init__()
            pass

        def validate_internal_state(self) -> bool:
            return True

"""
---
Type: Organ
Status: BETA
Version: 1.1.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] METABOLIC_DAG_SAFETY"
Summary: '代谢锁 (MetabolicLock)：负责对意图粒子拓扑与能量预算进行安全审计，拦截死锁与破产。'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metabolic Lock ≡ Module
# 内涵 ≝ {Metabolic, Lock}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, MetabolicLock)}
# 功能 ⊢ {Metabolic_Lock, Init_Metabolic, Validate_Lock}
# =============================================================================


_log = logging.getLogger(__name__)

class MetabolicLock(_BaseMembrane):
    """代谢锁 - 确保系统调度不进入死循环且不发生能量破产的物理防线"""

    def __init__(self) -> None:
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/metabolic_lock.py")

    def validate_dag(self, particles: list[Any]) -> tuple[bool, str, str]:
        """对粒子群进行 DAG 校验 (Topological Sort)。

        Args:
            particles: IntentParticle 实例列表。

        Returns:
            一个元组 (is_valid, level, reason)，其中 level 为 PASS, WARNING, 或 FATAL。
        """
        if not particles:
            return True, "PASS", "DAG_EMPTY"

        # 1. 构建邻接表与入度表
        adj: dict[str, list[str]] = {p.id: [] for p in particles}
        in_degree = {p.id: 0 for p in particles}
        all_ids = {p.id for p in particles}

        for p in particles:
            for dep_id in p.dependencies:
                if dep_id not in all_ids:
                    return False, "FATAL", f"Unresolvable dependency: {p.id} -> {dep_id}"

                adj[dep_id].append(p.id)
                in_degree[p.id] += 1

        # 2. Kahn's Algorithm
        queue: list[str] = [nid for nid in all_ids if in_degree[nid] == 0]
        count = 0

        while queue:
            u = queue.pop(0)
            count += 1
            for v in adj[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)

        # 3. 结果判定
        if count != len(particles):
            return False, "FATAL", "Circular dependency detected in the intent graph."

        return True, "PASS", "DAG_VALID"

    def validate_energy_budget(
        self, particles: list[Any], current_balance: float
    ) -> tuple[bool, str, str]:
        """验证任务粒子群的能量总预算。

        Args:
            particles: IntentParticle 实例列表。
            current_balance: 当前账户余额 (EU)。

        Returns:
            一个元组 (is_ok, level, reason)。
        """
        total_estimated = sum(p.estimated_eu for p in particles)

        if total_estimated > current_balance:
            return (
                False,
                "FATAL",
                f"Energy bankruptcy: Total required {total_estimated} EU > Balance {current_balance} EU.",
            )

        if total_estimated > current_balance * 0.5:
            return (
                True,
                "WARNING",
                f"High energy consumption: Total required {total_estimated} EU (> 50% Balance).",
            )

        return True, "PASS", "BUDGET_OK"

    def validate_internal_state(self) -> bool:
        """Real implementation using psutil for process resource check."""
        try:
            import os

            import psutil

            proc = psutil.Process(os.getpid())
            mem_info = proc.memory_info()
            mem_mb = mem_info.rss / 1024 / 1024
            cpu_pct = proc.cpu_percent(interval=0.1)

            # Soft limits: 4 GB RAM, 90 % CPU
            if mem_mb > 4096:
                return False
            if cpu_pct > 90:
                return False
            return True
        except ImportError:
            return True  # If psutil unavailable, don't block

    def monitor_agent_resources(
        self,
        agent_id: str,
        pid: int | None = None,
        max_cpu_pct: float = 80.0,
        max_mem_mb: float = 2048.0,
    ) -> dict[str, str | int | float | bool | None]:
        """Sample resource usage for an agent's process using psutil.

        Returns:
            {
                "agent_id": str,
                "pid": int | None,
                "cpu_pct": float,
                "mem_mb": float,
                "exceeded_cpu": bool,
                "exceeded_mem": bool,
                "status": "OK" | "CPU_HIGH" | "MEM_HIGH" | "CRITICAL" | "UNAVAILABLE"
            }
        """
        try:
            import os

            import psutil

            target_pid = pid if pid is not None else os.getpid()
            proc = psutil.Process(target_pid)
            mem_info = proc.memory_info()
            mem_mb = mem_info.rss / 1024 / 1024
            cpu_pct = proc.cpu_percent(interval=0.1)

            exceeded_cpu = cpu_pct > max_cpu_pct
            exceeded_mem = mem_mb > max_mem_mb

            if exceeded_cpu and exceeded_mem:
                status = "CRITICAL"
            elif exceeded_cpu:
                status = "CPU_HIGH"
            elif exceeded_mem:
                status = "MEM_HIGH"
            else:
                status = "OK"

            return {
                "agent_id": agent_id,
                "pid": target_pid,
                "cpu_pct": round(cpu_pct, 2),
                "mem_mb": round(mem_mb, 2),
                "exceeded_cpu": exceeded_cpu,
                "exceeded_mem": exceeded_mem,
                "status": status,
            }
        except (ImportError, OSError, ValueError, AttributeError) as exc:
            return {
                "agent_id": agent_id,
                "pid": pid,
                "cpu_pct": 0.0,
                "mem_mb": 0.0,
                "exceeded_cpu": False,
                "exceeded_mem": False,
                "status": "UNAVAILABLE",
            }
        except Exception:  # noqa: BLE001 — psutil.NoSuchProcess and similar
            return {
                "agent_id": agent_id,
                "pid": pid,
                "cpu_pct": 0.0,
                "mem_mb": 0.0,
                "exceeded_cpu": False,
                "exceeded_mem": False,
                "status": "UNAVAILABLE",
            }

    def set_hard_limits(
        self,
        max_memory_bytes: int | None = None,
        max_cpu_seconds: int | None = None,
    ) -> dict[str, str | bool]:
        """Set hard resource limits via resource.setrlimit.

        Returns {"memory_set": bool, "cpu_set": bool, "platform": str}.
        Gracefully degrades on platforms without setrlimit (e.g., Windows).
        On macOS: memory limit not supported (RLIMIT_AS may raise ValueError).
        """
        import sys

        result: dict[str, str | bool] = {
            "memory_set": False,
            "cpu_set": False,
            "platform": sys.platform,
        }
        try:
            import resource

            if max_cpu_seconds is not None:
                resource.setrlimit(
                    resource.RLIMIT_CPU,
                    (max_cpu_seconds, max_cpu_seconds + 60),
                )
                result["cpu_set"] = True
            if max_memory_bytes is not None:
                # RLIMIT_AS (virtual memory) — Linux only; raises ValueError on macOS
                try:
                    resource.setrlimit(
                        resource.RLIMIT_AS,
                        (max_memory_bytes, max_memory_bytes),
                    )
                    result["memory_set"] = True
                except (ValueError, AttributeError) as e:
                    _log.warning("memory limit set failed: %s", e)
        except (ImportError, OSError) as e:
            _log.warning("resource module import failed: %s", e)
        return result

    @staticmethod
    def ebpf_status() -> dict[str, str | bool]:
        """Return eBPF availability status.

        On Linux with bcc installed: would show real syscall monitoring.
        On macOS/Windows or without bcc: returns graceful degradation status.
        """
        import sys

        status: dict[str, str | bool] = {
            "available": False,
            "platform": sys.platform,
            "reason": "",
        }

        if sys.platform != "linux":
            status["reason"] = (
                f"eBPF requires Linux; current platform is {sys.platform}"
            )
            return status

        try:
            import bcc  # noqa: F401

            status["available"] = True
            status["reason"] = "bcc available — eBPF syscall tracing ready"
        except ImportError:
            status["reason"] = (
                "bcc not installed; install python3-bcc to enable eBPF tracing"
            )

        return status
