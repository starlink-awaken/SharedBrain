"""
In-Situ Governor (运行时就地治理器)
RFC: RFC-20260216-GOVERNANCE-INTERCEPTION
Author: @Worker-Claude
Updated: 2026-02-16

核心责任:
- 实现 5 阶段拦截校验 (S1-S5)
- 在运行时前拦截治理违规行为
- 与 HealthManager, InterruptManager 深度解耦
- 性能目标: < 50ms 延迟, 100% L0 覆盖率
"""

import time
import yaml
import fnmatch
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class GovernanceViolationType(str, Enum):
    """治理违规类型"""

    AXIOM_UNREACHABLE = "S1_axiom_unreachable"
    RESOURCE_EXHAUSTION = "S2_resource_exhaustion"
    CRITICAL_INTERRUPT = "S2_critical_interrupt"
    IRREVERSIBLE_UNAUDITEED = "S3_irreversible_unaudited"
    CROSS_LAYER_VIOLATION = "S4_cross_layer_violation"
    PRECEDENT_UNSTABLE = "S5_precedent_unstable"


@dataclass
class GovernanceViolation(Exception):
    """结构化治理违规异常"""

    violation_type: GovernanceViolationType
    action_id: str
    message: str
    remediation_advice: str = ""
    timestamp: float = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.violation_type.value,
            "action_id": self.action_id,
            "message": self.message,
            "remediation": self.remediation_advice,
            "timestamp": self.timestamp,
        }


class ActionStatus(str, Enum):
    """行动状态"""

    PERMITTED = "permitted"
    PREEMPTED = "preempted"
    DEGRADED = "degraded"
    DENIED = "denied"


@dataclass
class ActionIntent:
    """行动意图"""

    id: str
    actor: str
    target_path: str
    operation: str  # "read", "write", "execute"
    target_layer: int  # L-2 ~ L4
    reversible: bool = True
    priority: int = 3


class LayerMapLoader:
    """高效 layermap.yaml 加载与查询工具"""

    def __init__(self, layermap_path: str = ".layermap.yaml"):
        self.layermap_path = Path(layermap_path)
        self._cache: Dict[str, int] = {}
        self._layer_rules: Dict[int, List[str]] = {}
        self._exceptions: Dict[str, List[str]] = {}
        self._load_layermap()

    def _load_layermap(self):
        """加载 layermap.yaml"""
        if not self.layermap_path.exists():
            return

        try:
            with open(self.layermap_path, encoding="utf-8") as f:
                data = yaml.safe_load(f)

            # 构建 layer_rules
            if "layer_mapping" in data:
                for layer_str, patterns in data["layer_mapping"].items():
                    layer = self._parse_layer(layer_str)
                    self._layer_rules[layer] = patterns or []

            # 构建 exceptions
            if "exceptions" in data:
                self._exceptions = data["exceptions"]
        except Exception:
            pass

    def _parse_layer(self, layer_str: str) -> int:
        """解析层级字符串为整数"""
        if isinstance(layer_str, int):
            return layer_str
        layer_str = str(layer_str).upper()
        if layer_str == "L0":
            return 0
        if layer_str == "L-1":
            return -1
        if layer_str == "L-2":
            return -2
        # L1, L2, L3, L4 etc.
        return int(layer_str.replace("L", ""))

    def get_target_layer(self, target_path: str) -> int:
        """查询文件的目标层级 O(1) 缓存查询"""
        if target_path in self._cache:
            return self._cache[target_path]

        # 检查 readonly 和 ignored 异常
        if self._is_exception(target_path):
            self._cache[target_path] = 4  # 开放层
            return 4

        # 按优先级匹配：精确 → 前缀 → 通配符
        layer = self._match_layer(target_path)
        self._cache[target_path] = layer
        return layer

    def _is_exception(self, path: str) -> bool:
        """检查是否为异常文件"""
        exceptions = self._exceptions or {}

        # 检查 ignored
        for pattern in exceptions.get("ignored", []):
            if fnmatch.fnmatch(path, pattern):
                return True

        return False

    def _match_layer(self, path: str) -> int:
        """按优先级匹配文件的层级"""
        matched_layers = []

        for layer, patterns in self._layer_rules.items():
            for pattern in patterns:
                if fnmatch.fnmatch(path, pattern):
                    matched_layers.append(layer)
                    break

        # 取最小的层级（权限要求最高）
        if matched_layers:
            return min(matched_layers)

        # 默认为 L4 (开放)
        return 4

    def is_actor_authorized(self, actor_layer: int, target_layer: int) -> bool:
        """判断行动者是否有权限访问目标层"""
        # actor_layer 越小权限越高
        return actor_layer <= target_layer


class InSituGovernor:
    """就地治理器 - 五阶段拦截校验"""

    def __init__(
        self,
        layermap_path: str = ".layermap.yaml",
        health_manager=None,
        interrupt_manager=None,
        memory_path: str = "07-memory/02-knowledge/",
    ):
        self.layermap = LayerMapLoader(layermap_path)
        self.health_manager = health_manager
        self.interrupt_manager = interrupt_manager
        self.memory_path = Path(memory_path)
        self._precedent_cache: Dict[str, bool] = {}

    def pre_action_intercept(
        self,
        action: ActionIntent,
        actor_layer: int,
    ) -> ActionStatus:
        """
        五阶段拦截校验入口
        返回 ActionStatus 或抛出 GovernanceViolation
        """
        start_time = time.time()

        try:
            # S1: 公理溯源 (Axiom Trace)
            self._validate_axiom_trace(action)

            # S2a: Rule-I (高优先级中断检查)
            if self.interrupt_manager:
                self._validate_interrupts(action)

            # S2b: Rule-R (资源负载检查)
            if self.health_manager:
                self._validate_resource_load(action)

            # S3: 可逆性评估 (Reversibility)
            self._validate_reversibility(action)

            # S4: 层级对齐 (Layer Alignment)
            self._validate_layer_alignment(action, actor_layer)

            # S5: 先例比对 (Precedent)
            self._check_precedent(action)

            elapsed = time.time() - start_time
            if elapsed > 0.05:  # 50ms 警告
                pass  # 可记录性能日志

            return ActionStatus.PERMITTED

        except GovernanceViolation:
            raise
        except Exception as e:
            raise GovernanceViolation(
                violation_type=GovernanceViolationType.AXIOM_UNREACHABLE,
                action_id=action.id,
                message=f"Unknown governance error: {str(e)}",
            )

    def _validate_axiom_trace(self, action: ActionIntent) -> None:
        """S1: 公理溯源 - 检查动作是否能追溯到 00-origin 的顶层愿景"""
        # MVP: 检查 action 的 intent 字段是否非空
        # 完整版: 应从 memory 中查询类似的任务历史
        if not hasattr(action, "operation") or not action.operation:
            raise GovernanceViolation(
                violation_type=GovernanceViolationType.AXIOM_UNREACHABLE,
                action_id=action.id,
                message="Cannot trace action intent to any axiom",
                remediation_advice="Provide explicit intent linking to origin goals",
            )

    def _validate_interrupts(self, action: ActionIntent) -> None:
        """S2a: Rule-I 检查 - 是否有更高优先级中断"""
        # 调用 InterruptManager，但采用解耦方式
        try:
            interrupt = self.interrupt_manager.check_for_preemption(action.priority)
            if interrupt and interrupt.get("level", 3) < action.priority:
                raise GovernanceViolation(
                    violation_type=GovernanceViolationType.CRITICAL_INTERRUPT,
                    action_id=action.id,
                    message=f"Preempted by interrupt {interrupt['id']}",
                    remediation_advice="Wait for interrupt resolution",
                )
        except GovernanceViolation:
            raise
        except Exception:
            pass  # 中断管理器可能不可用，继续

    def _validate_resource_load(self, action: ActionIntent) -> None:
        """S2b: Rule-R 检查 - 资源是否超限"""
        try:
            # 调用 HealthManager，解耦方式
            # health_manager 返回降级等级，我们判断是否拒绝
            degradation = self.health_manager.get_degradation_level(
                self.health_manager.context_limit or 0.9
            )

            if degradation >= 3:  # 紧急状态
                raise GovernanceViolation(
                    violation_type=GovernanceViolationType.RESOURCE_EXHAUSTION,
                    action_id=action.id,
                    message="Resource exhaustion: emergency state detected",
                    remediation_advice="Trigger compact protocol and retry",
                )
        except GovernanceViolation:
            raise
        except Exception:
            pass  # 健康管理器可能不可用

    def _validate_reversibility(self, action: ActionIntent) -> None:
        """S3: 可逆性评估 - 检查不可逆操作是否获得审批"""
        if not action.reversible and action.operation == "write":
            # 不可逆写操作必须有显式审批标记
            # MVP: 检查 action 是否包含 audit_approved 标记
            if not hasattr(action, "audit_approved") or not action.audit_approved:
                raise GovernanceViolation(
                    violation_type=GovernanceViolationType.IRREVERSIBLE_UNAUDITEED,
                    action_id=action.id,
                    message="Irreversible operation without audit approval",
                    remediation_advice="Request INT1 audit approval",
                )

    def _validate_layer_alignment(self, action: ActionIntent, actor_layer: int) -> None:
        """S4: 层级对齐 - 检查是否跨层越权"""
        target_layer = self.layermap.get_target_layer(action.target_path)

        # 检查权限
        if not self.layermap.is_actor_authorized(actor_layer, target_layer):
            raise GovernanceViolation(
                violation_type=GovernanceViolationType.CROSS_LAYER_VIOLATION,
                action_id=action.id,
                message=f"Cross-layer violation: actor (L{actor_layer}) cannot modify L{target_layer}",
                remediation_advice=f"Escalate to Circle {-target_layer} for approval",
            )

    def _check_precedent(self, action: ActionIntent) -> None:
        """S5: 先例比对 - 检查历史中是否有类似失败"""
        # 简单的缓存实现
        cache_key = f"{action.operation}:{action.target_path}"

        if cache_key in self._precedent_cache:
            if not self._precedent_cache[cache_key]:
                # 历史上失败过
                raise GovernanceViolation(
                    violation_type=GovernanceViolationType.PRECEDENT_UNSTABLE,
                    action_id=action.id,
                    message="Similar operation failed in history",
                    remediation_advice="Review previous failure logs and adjust approach",
                )

    def record_precedent(self, action: ActionIntent, success: bool) -> None:
        """记录行动结果为先例"""
        cache_key = f"{action.operation}:{action.target_path}"
        self._precedent_cache[cache_key] = success


class GovernanceInterceptor:
    """治理拦截器 - 集成 InSituGovernor 的高级接口"""

    def __init__(self, governor: InSituGovernor, actor_layer: int = 3):
        self.governor = governor
        self.actor_layer = actor_layer

    def can_execute(self, action: ActionIntent) -> bool:
        """检查行动是否允许执行"""
        try:
            status = self.governor.pre_action_intercept(action, self.actor_layer)
            return status == ActionStatus.PERMITTED
        except GovernanceViolation:
            return False

    def execute_guarded(
        self,
        action: ActionIntent,
        executor_fn,
        *args,
        **kwargs,
    ) -> Any:
        """执行被治理保护的操作"""
        # 前置拦截
        status = self.governor.pre_action_intercept(action, self.actor_layer)

        if status != ActionStatus.PERMITTED:
            raise GovernanceViolation(
                violation_type=GovernanceViolationType.AXIOM_UNREACHABLE,
                action_id=action.id,
                message=f"Action not permitted: {status.value}",
            )

        # 执行操作
        try:
            result = executor_fn(*args, **kwargs)
            self.governor.record_precedent(action, True)
            return result
        except Exception as e:
            self.governor.record_precedent(action, False)
            raise


# 便捷工厂
def create_governor(
    layermap_path: str = ".layermap.yaml",
    health_manager=None,
    interrupt_manager=None,
) -> InSituGovernor:
    """创建就地治理器"""
    return InSituGovernor(
        layermap_path=layermap_path,
        health_manager=health_manager,
        interrupt_manager=interrupt_manager,
    )


if __name__ == "__main__":
    # 基础测试
    governor = create_governor()

    action = ActionIntent(
        id="test-001",
        actor="Worker-Claude",
        target_path="04-governance/02-standards/test.md",
        operation="write",
        target_layer=2,
        reversible=True,
    )

    try:
        status = governor.pre_action_intercept(action, actor_layer=3)
        print(f"✓ Action permitted: {status}")
    except GovernanceViolation as e:
        print(f"✗ Violation: {e.to_dict()}")
