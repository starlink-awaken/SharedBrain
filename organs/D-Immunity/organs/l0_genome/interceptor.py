from __future__ import annotations

import logging
from typing import Any

from .models import Action, RuleViolation, ValidationResult
from .rule_engine import RuleEngine
from .violation_logger import ViolationLogger

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for interceptor.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Interceptor ≡ Module
# 内涵 ≝ {Interceptor}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, Interceptor)}
# 功能 ⊢ {Init_Interceptor, Execute_Interceptor, Validate_Interceptor}
# =============================================================================


"""
L0-Genome 规则拦截器

职责:
1. 在 URI 路由前拦截所有操作
2. 执行规则验证
3. 拒绝违规操作
4. 记录审计日志

集成点：nucleus/Z-Microkernel/organs/sovereign_shield/
不可旁路：是 (集成到内核层)
"""

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


class RuleInterceptor(BaseMembrane):
    """
    规则拦截器

    职责:
    1. 在 URI 路由前拦截所有操作
    2. 执行规则验证
    3. 拒绝违规操作
    4. 记录审计日志

    集成点：nucleus/Z-Microkernel/organs/sovereign_shield/
    不可旁路：是
    """

    def __init__(self, rule_engine: RuleEngine) -> None:
        super().__init__()
        self._rule_engine = rule_engine
        self._enabled = True
        self._violation_logger = ViolationLogger()

    @property
    def enabled(self) -> bool:
        """获取拦截器状态"""
        return self._enabled

    @property
    def rule_engine(self) -> RuleEngine:
        """获取规则引擎实例"""
        return self._rule_engine

    def intercept(self, action: Action) -> ValidationResult:
        """
        拦截操作并验证

        调用时机：URI 路由之前
        不可旁路：是

        Args:
            action: 待拦截的操作

        Returns:
            验证结果
        """
        if not self._enabled:
            logger.warning("规则拦截器已禁用，跳过验证")
            return ValidationResult(is_valid=True)

        result = self._rule_engine.validate_action(action)

        if not result.is_valid:
            # 记录违规审计日志
            for violation in result.violations:
                self._log_violation(violation)

            logger.warning(
                f"规则验证失败：{result.message}",
                extra={
                    "action": {
                        "type": action.type,
                        "path": action.path,
                        "actor": action.actor,
                    },
                    "violations": [
                        {
                            "rule_id": v.rule_id,
                            "severity": v.severity.value,
                            "message": v.message,
                        }
                        for v in result.violations
                    ],
                },
            )

        return result

    def before_route(self, action: Action) -> dict | None:
        """
        路由前拦截

        如果验证失败，返回拒绝结果
        如果验证通过，返回 None 继续路由

        Args:
            action: 待路由的操作

        Returns:
            None(继续路由) 或 dict(拒绝响应)
        """
        result = self.intercept(action)

        if not result.is_valid:
            return {
                "success": False,
                "error": "Rule Violation",
                "message": result.message,
                "violations": [
                    {
                        "rule_id": v.rule_id,
                        "severity": v.severity.value,
                        "message": v.message,
                    }
                    for v in result.violations
                ],
            }

        return None

    def _log_violation(self, violation: RuleViolation) -> None:
        """记录违规日志"""
        self._violation_logger.log(violation)

    def enable(self) -> None:
        """启用拦截器"""
        self._enabled = True
        logger.info("规则拦截器已启用")

    def disable(self) -> None:
        """
        禁用拦截器

        注意：生产环境中此操作应该被严格限制
        """
        logger.warning("规则拦截器被禁用 - 此操作应被审计")
        self._enabled = False


class URIRouteRuleInterceptor(BaseMembrane):
    """
    URI 路由规则拦截器

    集成点：BOS-URI 路由前置
    位置：nucleus/Z-Microkernel/organs/uri_router.py
    不可旁路：是
    """

    def __init__(self, rule_engine: RuleEngine, enabled: bool = True):
        super().__init__()
        self._rule_engine = rule_engine
        self._enabled = enabled
        self._interceptor = RuleInterceptor(rule_engine)

    def wrap_router(self, router: Any) -> Any:
        """
        包装路由器，添加规则验证

        Args:
            router: 原始路由器

        Returns:
            包装后的路由器
        """
        original_route = getattr(router, "route", None)
        original_resolve = getattr(router, "resolve_uri", None)

        if not original_route and not original_resolve:
            logger.warning("路由器没有 route 或 resolve_uri 方法，无法包装")
            return router

        def wrapped_route(request: Any) -> Any:
            # 步骤 1: 从请求提取动作
            action = self._extract_action(request)

            # 步骤 2: 执行规则验证
            validation_result = self._rule_engine.validate_action(action)

            # 步骤 3: 验证失败则拒绝
            if not validation_result.is_valid:
                logger.warning(
                    f"规则验证失败：{validation_result.message}",
                    extra={"action": action, "violations": validation_result.violations},
                )

                # 返回 403 拒绝响应
                return self._create_forbidden_response(validation_result)

            # 步骤 4: 验证通过则继续路由
            return original_route(request)

        # 包装 route 方法
        if original_route:
            router.route = wrapped_route

        return router

    def _extract_action(self, request: Any) -> Action:
        """从 HTTP 请求提取动作"""
        return Action(
            type=getattr(request, "method", "UNKNOWN"),
            path=getattr(request, "path", "/"),
            params=getattr(request, "params", {}),
            body=getattr(request, "body", None),
            actor=getattr(request, "headers", {}).get("X-Actor-ID", "unknown"),
            intent=getattr(request, "headers", {}).get("X-Intent", None),
        )

    def _create_forbidden_response(self, validation_result: ValidationResult) -> dict:
        """创建 403 拒绝响应"""
        return {
            "status": 403,
            "body": {
                "error": "Rule Violation",
                "message": validation_result.message,
                "violations": [
                    {
                        "rule_id": v.rule_id,
                        "severity": v.severity.value,
                        "message": v.message,
                    }
                    for v in validation_result.violations
                ],
            },
        }
