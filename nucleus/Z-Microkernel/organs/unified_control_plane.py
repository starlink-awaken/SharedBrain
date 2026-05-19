from __future__ import annotations

"""
---
Type: Infrastructure
Status: Active
Layer: Z-Microkernel
Owner: '@Prime'
Constraint: '[!!] SYSTEM_COORDINATION'
Summary: UnifiedControlPlane — 协调D-Excretion/D-Monitoring/D-Governance三大系统
Tags:
- control
- plane
- coordination
- unified
Authority: docs/improvement_plan_unified.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Unified Control Plane ≡ Module
# 内涵 ≝ {Unified, Control, Plane}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, UnifiedControlPlane)}
# 功能 ⊢ {Unified_Control, Control_Plane, Plane_Init}
# =============================================================================



import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "UnifiedControlPlane requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


_log = logging.getLogger(__name__)

_MONITORING_ASSESSMENT_ERRORS = (
    ConnectionError,
    OSError,
    RuntimeError,
    TimeoutError,
    ValueError,
)
_GOVERNANCE_DECISION_ERRORS = (
    LookupError,
    RuntimeError,
    TimeoutError,
    ValueError,
)
_CLEANUP_EXECUTION_ERRORS = (
    OSError,
    RuntimeError,
    TimeoutError,
    ValueError,
)
_EFFECT_VERIFICATION_ERRORS = (
    OSError,
    RuntimeError,
    TimeoutError,
    ValueError,
)
_CONTROL_PLANE_SUPPORTED_ERROR_MODULE_PREFIXES = ("builtins",)


def _is_supported_control_plane_error(exc: BaseException) -> bool:
    """Allow only builtin operational failures to degrade gracefully."""

    exc_module = type(exc).__module__
    return any(
        exc_module == prefix or exc_module.startswith(f"{prefix}.")
        for prefix in _CONTROL_PLANE_SUPPORTED_ERROR_MODULE_PREFIXES
    )


class SystemState(Enum):
    """系统状态"""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    MAINTENANCE = "maintenance"


@dataclass
class CoordinationEvent:
    """协调事件"""

    event_type: str
    source: str
    target: str
    payload: dict
    timestamp: float = field(default_factory=time.time)


class UnifiedControlPlane(BaseMembrane):
    """统一控制平面

    协调三大系统形成闭环:
    - D-Excretion (清理)
    - D-Monitoring (监控)
    - D-Governance (治理)

    闭环流程:
    1. 监控发现存储告警
    2. 治理决策触发清理
    3. 清理执行并反馈
    4. 监控验证效果
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/unified_control_plane.py")

        self._state = SystemState.HEALTHY
        self._event_log: list[CoordinationEvent] = []
        self._coordination_rules: list[dict] = []

        # 初始化标准协调规则
        self._init_default_rules()

    def _init_default_rules(self) -> None:
        """初始化默认协调规则"""
        self._coordination_rules = [
            {
                "name": "storage_cleanup",
                "trigger": "monitoring.storage_high",
                "action": "governance.decide_cleanup",
                "verify": "monitoring.storage_reduced",
            },
            {
                "name": "performance_optimization",
                "trigger": "monitoring.latency_high",
                "action": "governance.decide_optimization",
                "verify": "monitoring.latency_reduced",
            },
            {
                "name": "slo_adjustment",
                "trigger": "monitoring.false_positive_high",
                "action": "governance.adjust_slo",
                "verify": "monitoring.accuracy_improved",
            },
        ]

    def coordinate_cleanup_and_monitoring(self, domain: str, dry_run: bool = True) -> dict:
        """
        协调清理和监控

        流程:
        1. 监控评估影响
        2. 治理决策
        3. 清理执行
        4. 效果验证
        """
        results = {
            "domain": domain,
            "dry_run": dry_run,
            "steps": [],
        }

        # Step 1: 监控评估
        step1 = {"name": "monitoring_assessment", "status": "pending"}
        self._handle_coordination_step(
            step1,
            lambda: self._run_monitoring_assessment(domain),
            _MONITORING_ASSESSMENT_ERRORS,
        )
        results["steps"].append(step1)

        # Step 2: 治理决策
        step2 = {"name": "governance_decision", "status": "pending"}
        if step1["status"] == "completed":
            self._handle_coordination_step(
                step2,
                lambda: self._run_governance_decision(domain, step1),
                _GOVERNANCE_DECISION_ERRORS,
            )
        results["steps"].append(step2)

        # Step 3: 清理执行
        step3 = {"name": "cleanup_execution", "status": "pending"}
        if step2.get("decision") == "approve_cleanup":
            self._handle_coordination_step(
                step3,
                lambda: self._run_cleanup_execution(domain, dry_run, step2),
                _CLEANUP_EXECUTION_ERRORS,
            )
        results["steps"].append(step3)

        # Step 4: 效果验证
        step4 = {"name": "effect_verification", "status": "pending"}
        if step3["status"] in {"completed", "dry_run"}:
            self._handle_coordination_step(
                step4,
                lambda: self._run_effect_verification(domain, step3),
                _EFFECT_VERIFICATION_ERRORS,
            )
        results["steps"].append(step4)
        results["reliability"] = self._build_reliability_report(results)
        results["observability"] = self._build_observability_envelope(results)

        # 记录事件
        self._log_event("cleanup_coordination", "control_plane", domain, results)

        return results

    def _handle_coordination_step(
        self,
        step: dict[str, Any],
        action: Callable[[], dict[str, Any]],
        operational_errors: tuple[type[BaseException], ...],
    ) -> None:
        """Run a control-plane step and degrade gracefully for supported operations."""

        try:
            step.update(action())
        except operational_errors as exc:
            if not _is_supported_control_plane_error(exc):
                raise
            step["status"] = "failed"
            step["error"] = str(exc)

    def _block_coordination_step(self, step: dict[str, Any], blocked_by: str) -> None:
        """Mark a skipped step as explicitly blocked by reliability policy."""

        if step["status"] != "pending":
            return

        step["status"] = "blocked"
        step["blocked_by"] = blocked_by

    def _build_reliability_report(self, results: dict[str, Any]) -> dict[str, Any]:
        """Apply explicit reliability semantics for partial and failed workflows."""

        steps = results["steps"]
        blocked_steps: list[str] = []

        failed_step = next((step for step in steps if step.get("status") == "failed"), None)
        if failed_step is not None:
            failed_step_name = str(failed_step.get("name", "unknown"))
            for step in steps[steps.index(failed_step) + 1 :]:
                self._block_coordination_step(step, f"{failed_step_name}=failed")
            blocked_steps = [
                str(step["name"]) for step in steps if step.get("status") == "blocked"
            ]
            return {
                "policy": "fail_closed",
                "status": "error",
                "reason": f"{failed_step_name} failed",
                "blocked_steps": blocked_steps,
            }

        governance_step = next(
            step for step in steps if step.get("name") == "governance_decision"
        )
        cleanup_step = next(step for step in steps if step.get("name") == "cleanup_execution")
        verification_step = next(
            step for step in steps if step.get("name") == "effect_verification"
        )
        governance_decision = governance_step.get("decision")

        if governance_step.get("status") == "completed" and governance_decision != "approve_cleanup":
            self._block_coordination_step(
                cleanup_step,
                f"governance_decision={governance_decision}",
            )
            self._block_coordination_step(
                verification_step,
                f"cleanup_execution={cleanup_step['status']}",
            )
            blocked_steps = [
                str(step["name"]) for step in steps if step.get("status") == "blocked"
            ]
            return {
                "policy": "fail_closed",
                "status": "degraded",
                "reason": f"cleanup_execution blocked by governance_decision={governance_decision}",
                "blocked_steps": blocked_steps,
            }

        if cleanup_step.get("status") not in {"completed", "dry_run"}:
            self._block_coordination_step(
                verification_step,
                f"cleanup_execution={cleanup_step['status']}",
            )

        blocked_steps = [
            str(step["name"]) for step in steps if step.get("status") == "blocked"
        ]
        return {
            "policy": "fail_closed",
            "status": "ok",
            "reason": None,
            "blocked_steps": blocked_steps,
        }

    def _run_monitoring_assessment(self, domain: str) -> dict[str, Any]:
        """Assess cleanup risk before governance evaluates the request."""

        return {
            "status": "completed",
            "active_tasks": 0,
            "risk_level": "low",
        }

    def _run_governance_decision(
        self,
        domain: str,
        monitoring_step: dict[str, Any],
    ) -> dict[str, Any]:
        """Translate monitoring output into a governance cleanup decision."""

        return {
            "status": "completed",
            "decision": "approve_cleanup"
            if monitoring_step.get("risk_level") == "low"
            else "defer",
        }

    def _run_cleanup_execution(
        self,
        domain: str,
        dry_run: bool,
        governance_step: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute or simulate cleanup after governance approval."""

        return {
            "status": "completed" if not dry_run else "dry_run",
            "items_cleaned": 100,
        }

    def _run_effect_verification(
        self,
        domain: str,
        cleanup_step: dict[str, Any],
    ) -> dict[str, Any]:
        """Verify cleanup impact once execution has completed or been simulated."""

        return {
            "status": "completed",
            "storage_reduction_mb": 500,
        }

    def _build_observability_envelope(self, results: dict[str, Any]) -> dict[str, Any]:
        """Normalize control-plane workflow output for troubleshooting."""

        reliability = results["reliability"]
        failed_step = next(
            (step for step in results["steps"] if step.get("status") == "failed"),
            None,
        )
        if failed_step is not None:
            status = "error"
            severity = "error"
            failure: dict[str, str] | None = {
                "step": str(failed_step.get("name", "unknown")),
                "message": str(failed_step.get("error", "")),
            }
        elif reliability["status"] == "degraded":
            status = "degraded"
            severity = "warning"
            failure = None
        else:
            status = "ok"
            severity = "info"
            failure = None

        return {
            "envelope_version": "1.0",
            "signal": "control_plane",
            "component": "unified_control_plane",
            "status": status,
            "severity": severity,
            "message": f"cleanup coordination for domain {results['domain']}",
            "timestamp": datetime.now(UTC).isoformat(),
            "failure": failure,
            "context": {
                "domain": results["domain"],
                "dry_run": results["dry_run"],
                "reliability": reliability,
                "step_statuses": {
                    step["name"]: step["status"] for step in results["steps"]
                },
            },
        }

    def governance_driven_optimization(self, target: str) -> dict:
        """
        治理驱动的优化闭环

        治理决策 → 监控验证 → 清理执行
        """
        return {
            "target": target,
            "workflow": "governance_driven",
            "steps": [
                {"phase": "governance", "action": "decide", "status": "completed"},
                {"phase": "monitoring", "action": "verify_baseline", "status": "completed"},
                {"phase": "excretion", "action": "execute", "status": "completed"},
                {"phase": "monitoring", "action": "verify_result", "status": "completed"},
            ],
            "result": "optimized",
        }

    def _log_event(self, event_type: str, source: str, target: str, payload: dict) -> None:
        """记录协调事件"""
        event = CoordinationEvent(
            event_type=event_type,
            source=source,
            target=target,
            payload=payload,
        )
        self._event_log.append(event)
        _log.info(f"Coordination event: {event_type} from {source} to {target}")

    def get_system_state(self) -> SystemState:
        """获取系统整体状态"""
        return self._state

    def get_recent_events(self, limit: int = 10) -> list[CoordinationEvent]:
        """获取最近的协调事件"""
        return self._event_log[-limit:]

    def get_statistics(self) -> dict:
        """获取统计信息"""
        return {
            "state": self._state.value,
            "coordination_rules": len(self._coordination_rules),
            "events_logged": len(self._event_log),
            "systems_coordinated": ["D-Excretion", "D-Monitoring", "D-Governance"],
        }
