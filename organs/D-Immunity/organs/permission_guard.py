"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

"""
Permission Guard — Unified permission checking and audit for B-OS.

This module implements role-based access control (RBAC) with quota enforcement
and tamper-evident audit logging.  It is the primary gate for all privileged
operations performed by B-OS workers.

Typical usage::

    guard = create_permission_guard(role_manager=rm, audit_ledger=ledger)
    result, reason = guard.check_permission(ctx)
    if result != PermissionResult.ALLOWED:
        raise PermissionError(reason)

---
Type: Security
Status: ACTIVE
Version: 1.0.0
Owner: '@Keeper'
Layer: L3
Constraint: "[!!] NEW_COMPONENT"
Summary: '权限守卫 - 统一权限检查和审计'
Tags:
- permission
- security
- audit
- quota
Authority: AGENTS.md
---
"""

import fnmatch
import logging
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PermissionGuard ≡ Security_Guard
# 内涵 ≝ {Authenticate, Authorize, Audit}
# 外延 ≝ {g | g ∈ D-Immunity ∧ protects(g, Operations)}
# 功能 ⊢ {CheckPermission, LogAccess, EnforceQuota}
# =============================================================================

__all__ = [
    "PermissionGuard",
    "PermissionResult",
    "AuditEvent",
    "PermissionContext",
    "create_permission_guard",
]

# See: nucleus/interfaces/role.py for IRole/Permission contracts
# See: organs/D-Memory/organs/role_manager.py for RoleManager implementation
_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Path traversal protection
# ---------------------------------------------------------------------------


def _normalize_resource_path(resource: str) -> str | None:
    """Normalize resource path and reject traversal attempts.

    Returns None if path is malicious/invalid.
    """
    if not isinstance(resource, str) or not resource:
        return None
    # Reject null bytes
    if "\x00" in resource:
        return None
    # For BOS URI scheme, validate format
    if resource.startswith("bos://"):
        return resource  # URI format, allow as-is
    # For filesystem-like paths, check for traversal
    import posixpath
    normalized = posixpath.normpath(resource)
    if ".." in normalized.split("/"):
        _log.warning("Rejected path traversal attempt: %r", resource)
        return None
    return resource


class PermissionResult(Enum):
    """权限检查结果"""

    ALLOWED = "allowed"
    DENIED = "denied"
    QUOTA_EXCEEDED = "quota_exceeded"


@dataclass
class AuditEvent:
    """审计事件"""

    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))

    # 操作者
    actor_role: str = ""
    actor_worker: str = ""

    # 操作信息
    operation: str = ""
    resource: str = ""

    # 结果
    result: str = ""  # allowed / denied / error
    reason: str | None = None

    # 上下文
    context: dict[str, Any] = field(default_factory=dict)

    # 元数据
    ip_address: str | None = None

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "timestamp": self.timestamp.isoformat(),
            "actor_role": self.actor_role,
            "actor_worker": self.actor_worker,
            "operation": self.operation,
            "resource": self.resource,
            "result": self.result,
            "reason": self.reason,
            "context": self.context,
            "ip_address": self.ip_address,
        }


@dataclass
class PermissionContext:
    """权限检查上下文"""

    role_id: str
    worker_id: str
    operation: str
    resource: str
    task_id: str | None = None
    budget_eu: float | None = None


class PermissionGuard(BaseMembrane):
    """权限守卫 — 统一权限检查和审计。

    职责：
    1. 验证操作权限
    2. 检查资源访问（支持通配符匹配）
    3. 执行资源配额
    4. 记录审计日志

    RBAC 权限检查流程（5 步）：

    1. **role_check** — 从 ``role_manager`` 获取角色权限定义（含 TTL 缓存）。
    2. **quota_check** — 若 ``context.budget_eu`` 不为空，调用 ``economy_service``
       验证 EU 配额是否充足；异常时降级为 DENIED。
    3. **ttl_check** — 权限缓存 TTL（默认 300 s）到期后自动失效并重新拉取。
    4. **audit** — 无论结果如何，将 :class:`AuditEvent` 写入内存队列
       （最多 :attr:`_MAX_AUDIT_EVENTS` 条，LRU 淘汰最旧事件）
       及可选的 ``audit_ledger``。
    5. **return** — 返回 ``(PermissionResult, reason)`` 二元组。

    通配符资源匹配语法（由 :meth:`_matches_resource` 提供）：

    - ``"*"``          → 匹配任意资源
    - ``"data/*"``     → 匹配所有 ``data/`` 前缀的资源
    - ``"data/**.json"`` → 匹配 ``data/`` 下任意层级的 ``.json`` 文件

    匹配由 :func:`fnmatch.fnmatch` 实现，``*`` 可跨目录层级匹配。
    """

    _MAX_AUDIT_EVENTS: int = 10_000
    """内存审计队列容量上限。超出时自动 LRU 淘汰最旧事件（deque maxlen 语义）。"""

    def __init__(
        self,
        role_manager: Any | None = None,
        audit_logger: Any | None = None,
        economy_service: Any | None = None,
        audit_ledger: Any | None = None,
    ):
        super().__init__(metadata_path="organs/D-Immunity/organs/permission_guard.py")
        self.role_manager = role_manager
        self.audit_logger = audit_logger
        self.economy_service = economy_service
        self.audit_ledger = audit_ledger

        # 内存审计日志（超出 _MAX_AUDIT_EVENTS 时 LRU 淘汰最旧事件）
        self._audit_events: deque[AuditEvent] = deque(maxlen=self._MAX_AUDIT_EVENTS)

        # 角色权限缓存
        self._permission_cache: dict[str, tuple[dict, float]] = {}
        self._cache_ttl = 300  # 秒（TTL=300s per spec）

    def check_permission(
        self,
        context: PermissionContext,
    ) -> tuple[PermissionResult, str]:
        """Check whether *context* describes an allowed operation.

        Validates role permissions, resource access, and optional EU quota in
        sequence.  Every decision — allowed or denied — is written to the
        in-memory audit queue and, when injected, to the persistent
        ``audit_logger`` and ``audit_ledger``.

        Args:
            context: A fully-populated :class:`PermissionContext` describing
                the requesting role, worker, target operation and resource.

        Returns:
            A ``(result, reason)`` tuple.  *result* is one of
            :class:`PermissionResult`.  *reason* is ``None`` on
            :attr:`PermissionResult.ALLOWED`; otherwise a short human-readable
            explanation of why the request was rejected.

        Raises:
            No exceptions are raised — all errors are handled internally and
            translated to :attr:`PermissionResult.DENIED`.
        """
        # 0a. Input type validation
        if not isinstance(context.resource, str) or not isinstance(context.operation, str):
            _log.warning(
                "check_permission: invalid types resource=%r action=%r",
                type(context.resource),
                type(context.operation),
            )
            return PermissionResult.DENIED, "invalid input types"

        # 0b. Path traversal protection
        safe_resource = _normalize_resource_path(context.resource)
        if safe_resource is None:
            _log.warning(
                "check_permission: rejected invalid resource path: %r",
                context.resource,
            )
            return PermissionResult.DENIED, "invalid resource path"

        # 1. 获取角色权限
        role_permissions = self._get_role_permissions(context.role_id)

        if not role_permissions:
            # 没有权限定义，默认拒绝
            self._log_access_denied(
                context=context,
                reason="No permissions defined for role",
            )
            return PermissionResult.DENIED, "Role not authorized"

        # 2. 检查操作权限
        if not self._check_operation_permission(role_permissions, context.operation):
            self._log_access_denied(
                context=context,
                reason=f"Operation {context.operation} not allowed",
            )
            return PermissionResult.DENIED, "Operation not permitted"

        # 3. 检查资源权限
        if not self._check_resource_permission(role_permissions, context.resource):
            self._log_access_denied(
                context=context,
                reason=f"Resource {context.resource} not accessible",
            )
            return PermissionResult.DENIED, "Resource not accessible"

        # 4. 检查资源配额
        if context.budget_eu:
            try:
                quota_allowed, quota_reason = self._check_quota(context.role_id, context.budget_eu)
            except (sqlite3.Error, OSError, ValueError) as e:
                _log.error("quota_check failed, defaulting to DENIED: %s", e)
                return PermissionResult.DENIED, "quota check unavailable"
            if not quota_allowed:
                self._log_quota_exceeded(context)
                return PermissionResult.QUOTA_EXCEEDED, quota_reason or "EU quota exceeded"

        # 5. 记录审计日志
        self._log_access_allowed(context)

        return PermissionResult.ALLOWED, ""

    def _get_role_permissions(self, role_id: str) -> dict | None:
        """获取角色权限"""
        # 尝试从缓存获取
        cache_key = role_id
        if cache_key in self._permission_cache:
            cached_perms, expire_at = self._permission_cache[cache_key]
            if time.monotonic() < expire_at:
                return cached_perms
            # TTL 过期，删除缓存条目并重新获取
            del self._permission_cache[cache_key]

        # 从 RoleManager 获取
        if self.role_manager:
            try:
                role = self.role_manager.get_role(role_id)
                if role and hasattr(role, "permissions"):
                    perms = role.permissions
                    if isinstance(perms, dict):
                        self._permission_cache[cache_key] = (perms, time.monotonic() + self._cache_ttl)
                        return perms
            except (TypeError, AttributeError, ValueError) as e:
                _log.warning("Failed to get role permissions: %s", e)

        return None

    @staticmethod
    def _matches_resource(pattern: str, resource: str) -> bool:
        """Check whether *resource* matches *pattern*.

        Supported wildcard syntax:

        - ``"*"``            — matches any resource string.
        - ``"data/*"``       — matches any resource with the ``data/`` prefix.
        - ``"data/**.json"`` — matches any ``.json`` file anywhere under ``data/``.

        Internally delegates to :func:`fnmatch.fnmatch`; note that ``*``
        matches path separators, so prefix patterns work across directory levels.

        Args:
            pattern: A glob-style pattern string.
            resource: The resource identifier to test.

        Returns:
            ``True`` when *resource* matches *pattern*, ``False`` otherwise.
        """
        if pattern == "*":
            return True
        return fnmatch.fnmatch(resource, pattern)

    def _check_operation_permission(
        self,
        permissions: dict,
        operation: str,
    ) -> bool:
        """检查操作权限"""
        allowed_ops = permissions.get("allowed_operations", [])

        # 支持通配符
        for allowed in allowed_ops:
            if allowed == "*":
                return True
            if allowed.endswith(".*"):
                prefix = allowed[:-1]
                if operation.startswith(prefix):
                    return True
            if operation == allowed:
                return True

        return False

    def _check_resource_permission(
        self,
        permissions: dict,
        resource: str,
    ) -> bool:
        """检查资源权限（支持 fnmatch 通配符）"""
        domain_access = permissions.get("domain_access", [])

        # 空列表表示没有限制
        if not domain_access:
            return True

        # 使用 _matches_resource 支持通配符匹配
        for domain in domain_access:
            if self._matches_resource(domain, resource):
                return True

        return False

    def _check_quota(
        self,
        role_id: str,
        budget_eu: float,
    ) -> tuple[bool, str | None]:
        """检查资源配额

        Returns:
            (allowed, reason): allowed=True if quota not exceeded, reason explains denial.
        """
        if not self.economy_service:
            # 没有经济服务，默认允许
            return (True, None)

        try:
            ok = self.economy_service.check_quota(role_id, budget_eu)
            if ok:
                return (True, None)
            return (False, "Quota limit exceeded")
        except (TypeError, AttributeError, ValueError) as e:
            _log.warning("Quota check failed: %s", e)
            return (False, f"quota check failed: {e}")  # Fail-closed: deny on error

    def _log_access_allowed(self, context: PermissionContext) -> None:
        """记录允许的访问"""
        event = AuditEvent(
            actor_role=context.role_id,
            actor_worker=context.worker_id,
            operation=context.operation,
            resource=context.resource,
            result="allowed",
            context={
                "task_id": context.task_id,
                "budget_eu": context.budget_eu,
            },
        )
        self._audit_events.append(event)

        if self.audit_logger:
            self.audit_logger.log(event)

    def _log_access_denied(
        self,
        context: PermissionContext,
        reason: str,
    ) -> None:
        """记录拒绝的访问，写入内存审计队列、审计账本（如注入）并发出 warning 日志。"""
        _log.warning(
            "Access denied: role=%s worker=%s operation=%s resource=%s reason=%s",
            context.role_id,
            context.worker_id,
            context.operation,
            context.resource,
            reason,
        )
        event = AuditEvent(
            actor_role=context.role_id,
            actor_worker=context.worker_id,
            operation=context.operation,
            resource=context.resource,
            result="denied",
            reason=reason,
            context={
                "task_id": context.task_id,
                "budget_eu": context.budget_eu,
            },
        )
        self._audit_events.append(event)

        if self.audit_logger:
            self.audit_logger.log(event)

        if self.audit_ledger:
            self.audit_ledger.log_action(
                actor=f"{context.role_id}/{context.worker_id}",
                action=context.operation,
                resource=context.resource,
                result="denied",
                details={"reason": reason, "task_id": context.task_id},
            )

    def _log_quota_exceeded(self, context: PermissionContext) -> None:
        """记录配额超出，写入内存审计队列、审计账本（如注入）并发出 warning 日志。"""
        _log.warning(
            "Quota exceeded: role=%s worker=%s operation=%s budget_eu=%s",
            context.role_id,
            context.worker_id,
            context.operation,
            context.budget_eu,
        )
        event = AuditEvent(
            actor_role=context.role_id,
            actor_worker=context.worker_id,
            operation=context.operation,
            resource=context.resource,
            result="quota_exceeded",
            reason="EU quota exceeded",
            context={"budget_eu": context.budget_eu},
        )
        self._audit_events.append(event)

        if self.audit_logger:
            self.audit_logger.log(event)

        if self.audit_ledger:
            self.audit_ledger.log_action(
                actor=f"{context.role_id}/{context.worker_id}",
                action=context.operation,
                resource=context.resource,
                result="quota_exceeded",
                details={"budget_eu": context.budget_eu, "task_id": context.task_id},
            )

    def get_audit_log(
        self,
        role_id: str | None = None,
        limit: int = 100,
    ) -> list[AuditEvent]:
        """获取审计日志"""
        events = self._audit_events

        if role_id:
            events = [e for e in events if e.actor_role == role_id]

        return events[-limit:]


# =============================================================================
# 便捷函数
# =============================================================================


def create_permission_guard(
    role_manager: object | None = None,
    economy_service: object | None = None,
    audit_ledger: object | None = None,
) -> PermissionGuard:
    """创建权限守卫"""
    return PermissionGuard(
        role_manager=role_manager,
        economy_service=economy_service,
        audit_ledger=audit_ledger,
    )
