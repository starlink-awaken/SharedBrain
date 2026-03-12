# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ Synapse_Router
# 内涵 ≝ {Route, Dispatch, Balance, Retry}
# 外延 ≝ {s | s ∈ Z-Microkernel ∧ routes(s, Tasks_to_Synapses)}
# 功能 ⊢ {IntelligentRouting, LoadBalancing, CircuitBreaking, RetryLogic}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: AGENTS.md
Layer: L2
Summary: 'Synapse Router - Intelligent task routing to ISynapseWorker instances'
Tags:
- synapse
- router
- load-balancer
- circuit-breaker
---
"""

import logging
import threading
import time
from dataclasses import dataclass, field
from enum import Enum
from threading import Lock
from typing import Any

from nucleus.interfaces.synapse import MessageEnvelope
from nucleus.Z_Microkernel.mesh.synapse.registry import (
    SynapseRecord,
    SynapseRegistry,
    SynapseStatus,
    get_synapse_registry,
)

__all__ = ["SynapseRouter", "RoutingStrategy", "CircuitBreaker", "RoutingRule", "get_synapse_router"]

# ---------------------------------------------------------------------------
# Module-level cost-ordering constants (shared across routing strategies)
# ---------------------------------------------------------------------------
_COST_OPTIMIZED_ORDER: dict[str, int] = {"low": 0, "medium": 1, "high": 2}
_PERFORMANCE_ORDER: dict[str, int] = {"high": 0, "medium": 1, "low": 2}

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Capability-pattern inference rules: first match wins.
# Defined after RoutingStrategy enum — populated at end of class definitions.
# Each entry is (keyword, strategy); keyword matched case-insensitively
# against envelope.payload["capabilities"] items and payload["content"].
# ---------------------------------------------------------------------------
# NOTE: forward-reference — populated after RoutingStrategy is defined below.
_INFER_RULES: list[tuple[str, RoutingStrategy]] = []  # filled after RoutingStrategy


class RoutingStrategy(Enum):
    """路由策略"""

    COST_OPTIMIZED = "cost_optimized"  # 成本优先 - 选满足需求的最便宜
    PERFORMANCE = "performance"  # 性能优先 - 选最高性能
    ROUND_ROBIN = "round_robin"  # 轮询
    CAPABILITY_MATCH = "capability"  # 能力匹配度优先
    EU_BUDGET = "eu_budget"  # EU预算匹配


# Populate _INFER_RULES now that RoutingStrategy is defined.
#
# 设计来源：根据 B-OS 任务类型分析（见 docs/routing-strategy-design.md）将
# 常见任务关键词映射到最优路由策略，共 12 条规则（3 个策略组）：
#
#   COST_OPTIMIZED（3 条）：低复杂度、高频调用任务，选最便宜可用节点
#     - embed / summarize / quick
#
#   PERFORMANCE（7 条）：需要最强算力的任务，优先选高性能节点
#     - search / query / code / implement / function / symphony / orchestrate
#
#   ROUND_ROBIN（2 条）：长连接或流式任务，均匀分摊负载
#     - stream / watch
#
# 匹配规则：遍历列表取 *第一个* 匹配项（大小写不敏感），未命中则由调用方
# 决策（默认 CAPABILITY_MATCH）。新增规则时请按策略组插入并补充注释。
#
# Order matters: first match wins. Keyword is checked case-insensitively.
_INFER_RULES = [
    ("embed",       RoutingStrategy.COST_OPTIMIZED),   # embedding tasks → cheapest worker
    ("summarize",   RoutingStrategy.COST_OPTIMIZED),   # summarise text → cost-sensitive
    ("quick",       RoutingStrategy.COST_OPTIMIZED),   # quick queries → cost-optimised
    ("search",      RoutingStrategy.PERFORMANCE),      # search → fastest response
    ("query",       RoutingStrategy.PERFORMANCE),      # DB/knowledge queries → performance
    ("code",        RoutingStrategy.PERFORMANCE),      # code generation → best model
    ("implement",   RoutingStrategy.PERFORMANCE),      # implementation tasks → performance
    ("function",    RoutingStrategy.PERFORMANCE),      # function writing → performance
    ("symphony",    RoutingStrategy.PERFORMANCE),      # orchestration → performance
    ("orchestrate", RoutingStrategy.PERFORMANCE),      # multi-agent coordination
    ("stream",      RoutingStrategy.ROUND_ROBIN),      # streaming → distribute load evenly
    ("watch",       RoutingStrategy.ROUND_ROBIN),      # watch/subscribe → round-robin
]


class CircuitState(Enum):
    """熔断器状态"""

    CLOSED = "closed"  # 正常
    OPEN = "open"  # 熔断 - 拒绝请求
    HALF_OPEN = "half_open"  # 半开 - 允许测试请求


@dataclass
class CircuitBreaker:
    """熔断器 - 防止级联故障"""

    failure_threshold: int = 5
    recovery_timeout: float = 30.0
    half_open_max_calls: int = 3

    state: CircuitState = field(default=CircuitState.CLOSED)
    failure_count: int = field(default=0)
    success_count: int = field(default=0)
    last_failure_time: float = field(default=0.0)
    half_open_calls: int = field(default=0)
    _lock: Lock = field(default_factory=Lock)

    def can_execute(self) -> bool:
        """检查是否可以执行请求"""
        with self._lock:
            if self.state == CircuitState.CLOSED:
                return True

            if self.state == CircuitState.OPEN:
                if time.time() - self.last_failure_time >= self.recovery_timeout:
                    self.state = CircuitState.HALF_OPEN
                    self.half_open_calls = 0
                    # [P0 fix] 重置 success_count，防止上一轮 HALF_OPEN 残留计数
                    # 加速下一轮关闭（场景：HALF_OPEN→success_count=1→failure
                    # →OPEN→恢复→HALF_OPEN，若不清零则只需 half_open_max_calls-1
                    # 次成功即可错误关闭熔断器）
                    self.success_count = 0
                    _log.info("Circuit breaker transitioning to HALF_OPEN")
                    return True
                return False

            if self.state == CircuitState.HALF_OPEN:
                if self.half_open_calls < self.half_open_max_calls:
                    self.half_open_calls += 1
                    return True
                return False

            return True

    def record_success(self) -> None:
        """记录成功"""
        with self._lock:
            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.half_open_max_calls:
                    self.state = CircuitState.CLOSED
                    self.failure_count = 0
                    self.success_count = 0
                    _log.info("Circuit breaker CLOSED (recovered)")
            else:
                self.failure_count = 0

    def record_failure(self) -> None:
        """记录失败"""
        with self._lock:
            self.failure_count += 1
            self.last_failure_time = time.time()

            if self.state == CircuitState.HALF_OPEN:
                self.state = CircuitState.OPEN
                _log.warning("Circuit breaker OPEN (recovery failed)")
            elif self.failure_count >= self.failure_threshold:
                self.state = CircuitState.OPEN
                _log.warning(f"Circuit breaker OPEN (failure count: {self.failure_count})")


@dataclass
class RoutingRule:
    """路由规则"""

    task_type: str
    required_capabilities: list[str]
    min_eu_budget: float
    preferred_strategy: RoutingStrategy
    fallback_synapses: list[str] = field(default_factory=list)
    timeout_seconds: float = 60.0
    max_retries: int = 2


class SynapseRouter:
    """
    突触路由器 - 智能任务路由和负载均衡

    功能:
    1. 基于策略的智能路由
    2. 熔断器模式防止级联故障
    3. 自动重试机制
    4. EU预算管理
    5. 任务分发到突触
    """

    def __init__(self, registry: SynapseRegistry = None):
        """
        初始化路由器

        Args:
            registry: 突触注册表实例，如果为None则使用全局实例
        """
        self.registry = registry or get_synapse_registry()
        self._circuit_breakers: dict[str, CircuitBreaker] = {}
        self._routing_rules: dict[str, RoutingRule] = {}
        self._default_strategy = RoutingStrategy.COST_OPTIMIZED
        self._lock = Lock()
        # Thread-local storage replaces the instance-level _pending_envelope
        # to ensure safe concurrent routing without race conditions.
        self._local = threading.local()
        # In-flight envelope tracker: envelope_id → (envelope, enqueue_time).
        # Cleaned up periodically via _cleanup_stale_pending to prevent memory
        # leaks from routing operations that exit without explicit removal.
        self._pending: dict[str, tuple[MessageEnvelope, float]] = {}
        self._route_count: int = 0

        # 默认路由规则
        self._setup_default_rules()

        _log.info("SynapseRouter initialized")

    # ------------------------------------------------------------------
    # Thread-local envelope helpers (replaces instance-level _pending_envelope)
    # ------------------------------------------------------------------

    def _set_pending_envelope(self, envelope: MessageEnvelope | None) -> None:
        """Store *envelope* in thread-local storage for use by :meth:`_sort_by_strategy`.

        Args:
            envelope: The MessageEnvelope currently being routed, or ``None`` to clear.

        Returns:
            None
        """
        self._local.pending_envelope = envelope

    def _get_pending_envelope(self) -> MessageEnvelope | None:
        """Retrieve the envelope stored by :meth:`_set_pending_envelope` for this thread.

        Returns:
            The pending :class:`~nucleus.interfaces.synapse.MessageEnvelope` for the
            current thread, or ``None`` if none has been set.
        """
        return getattr(self._local, "pending_envelope", None)

    def _clear_pending_envelope(self) -> None:
        self._local.pending_envelope = None

    def _validate_worker_capabilities(
        self,
        worker_card: AgentCard,
        required_capabilities: list[str],
    ) -> bool:
        """Verify worker has all required capabilities from the envelope.

        Args:
            worker_card: The :class:`~nucleus.interfaces.synapse.AgentCard`
                describing the candidate worker.
            required_capabilities: List of capability identifiers that the
                worker must possess.  An empty list means any worker qualifies.

        Returns:
            ``True`` if the worker satisfies every required capability;
            ``False`` otherwise, after emitting a DEBUG log entry that names
            the missing capabilities.
        """
        if not required_capabilities:
            return True  # No requirements = any worker is valid
        worker_caps = set(worker_card.capabilities)
        missing = set(required_capabilities) - worker_caps
        if missing:
            _log.debug(
                "Worker (caps=%s) missing required capabilities: %s",
                worker_card.capabilities,
                missing,
            )
            return False
        return True

    def _check_eu_budget(self, envelope: MessageEnvelope) -> tuple[bool, str]:
        """Check if envelope's EU budget allows routing.

        A budget of exactly zero is treated as exhausted because
        :class:`~nucleus.interfaces.synapse.MessageEnvelope.__post_init__`
        already guarantees ``eu_budget >= 0``; the only meaningful "no limit"
        sentinel is a *missing* attribute (``None``).

        Args:
            envelope: The :class:`~nucleus.interfaces.synapse.MessageEnvelope`
                whose ``eu_budget`` field is inspected.

        Returns:
            A ``(allowed, reason)`` tuple.  *allowed* is ``True`` when the
            budget is positive or absent; ``False`` when the budget is
            exhausted (i.e. ``<= 0``).  *reason* is a short human-readable
            explanation suitable for logging or a rejection receipt.
        """
        eu_budget = getattr(envelope, "eu_budget", None)
        if eu_budget is None:
            return True, "no budget limit"
        if eu_budget <= 0:
            return False, f"EU budget exhausted: {eu_budget}"
        return True, "ok"

    def _cleanup_stale_pending(self, max_age_seconds: float = 300.0) -> int:
        """Remove in-flight entries older than *max_age_seconds*.

        Prevents unbounded memory growth when routing operations exit without
        explicitly removing their :attr:`_pending` entries (e.g. after
        unexpected exceptions escaping the try/finally in :meth:`route`).

        Args:
            max_age_seconds: Maximum age in seconds before an entry is
                considered stale and evicted.  Defaults to 300 s (5 min).

        Returns:
            Number of stale entries removed.
        """
        now = time.time()
        stale_keys = [
            eid
            for eid, (_, enqueue_time) in self._pending.items()
            if now - enqueue_time > max_age_seconds
        ]
        for key in stale_keys:
            self._pending.pop(key, None)
        if stale_keys:
            _log.debug("Cleaned %d stale pending envelope(s)", len(stale_keys))
        return len(stale_keys)

    def _setup_default_rules(self) -> None:
        """设置默认路由规则"""
        default_rules = [
            RoutingRule(
                task_type="llm_quick_query",
                required_capabilities=["llm", "text_generation"],
                min_eu_budget=10.0,
                preferred_strategy=RoutingStrategy.COST_OPTIMIZED,
                timeout_seconds=30.0,
                max_retries=1,
            ),
            RoutingRule(
                task_type="code_generation",
                required_capabilities=["llm", "code"],
                min_eu_budget=50.0,
                preferred_strategy=RoutingStrategy.PERFORMANCE,
                timeout_seconds=120.0,
                max_retries=2,
            ),
            RoutingRule(
                task_type="external_cli_task",
                required_capabilities=["cli", "external"],
                min_eu_budget=100.0,
                preferred_strategy=RoutingStrategy.CAPABILITY_MATCH,
                timeout_seconds=300.0,
                max_retries=1,
            ),
            RoutingRule(
                task_type="symphony_orchestration",
                required_capabilities=["orchestration", "multi_agent"],
                min_eu_budget=200.0,
                preferred_strategy=RoutingStrategy.PERFORMANCE,
                timeout_seconds=600.0,
                max_retries=3,
            ),
        ]

        for rule in default_rules:
            self.register_rule(rule)

    def register_rule(self, rule: RoutingRule) -> None:
        """
        注册路由规则

        Args:
            rule: 路由规则
        """
        with self._lock:
            self._routing_rules[rule.task_type] = rule
        _log.debug(f"Registered routing rule for task type: {rule.task_type}")

    def get_rule(self, task_type: str) -> RoutingRule | None:
        """获取路由规则"""
        with self._lock:
            return self._routing_rules.get(task_type)

    def _get_circuit_breaker(self, synapse_id: str) -> CircuitBreaker:
        """获取或创建熔断器"""
        if synapse_id not in self._circuit_breakers:
            self._circuit_breakers[synapse_id] = CircuitBreaker()
        return self._circuit_breakers[synapse_id]

    # API-STABLE: do not change signature without version bump
    def route(
        self, envelope: MessageEnvelope, task_type: str = None, strategy: RoutingStrategy = None
    ) -> tuple[bool, dict[str, Any]]:
        """Route a message envelope to the best available synapse worker.

        Performs EU-budget gating, candidate discovery, strategy-based sorting,
        circuit-breaker checks, per-worker capability validation, dispatch, and
        exponential-backoff retries in a single call.  The envelope is tracked
        in :attr:`_pending` for the duration of the call and removed on every
        exit path (success, failure, or exception) via ``try/finally``.

        Args:
            envelope: The :class:`~nucleus.interfaces.synapse.MessageEnvelope`
                to route.  Envelopes with ``eu_budget <= 0`` are rejected
                immediately with an ``EU_BUDGET_EXHAUSTED`` error; this acts as
                a hard stop preventing runaway EU overspend.
            task_type: Optional task-type string used to look up a
                :class:`RoutingRule`.  When ``None`` the rule is inferred from
                envelope payload content via :meth:`_infer_rule`.
            strategy: Optional override for the routing strategy.  When
                supplied it takes precedence over the rule's
                ``preferred_strategy``.

        Returns:
            ``(True, result)`` on successful dispatch, where *result* contains
            ``status``, ``synapse_id``, ``receipt_id``, and ``estimated_eu``.
            ``(False, result)`` on failure; *result* contains ``status``,
            ``error``, and ``message`` fields.

        Raises:
            RuntimeError: If no candidate workers can be discovered for the
                required capabilities after all retries are exhausted.
        """
        # --- EU budget guard: hard stop before any routing work ---
        allowed, budget_reason = self._check_eu_budget(envelope)
        if not allowed:
            _log.warning("Route rejected for %s: %s", envelope.id, budget_reason)
            return False, {
                "status": "rejected",
                "error": "EU_BUDGET_EXHAUSTED",
                "message": budget_reason,
            }

        # --- Periodic stale-pending cleanup (every 100 routes) ---
        self._route_count += 1
        if self._route_count % 100 == 0:
            self._cleanup_stale_pending()

        # --- Track envelope as in-flight ---
        self._pending[envelope.id] = (envelope, time.time())
        try:
            return self._route_impl(envelope, task_type, strategy)
        finally:
            self._pending.pop(envelope.id, None)

    def _route_impl(
        self,
        envelope: MessageEnvelope,
        task_type: str = None,
        strategy: RoutingStrategy = None,
    ) -> tuple[bool, dict[str, Any]]:
        """Internal routing implementation invoked by :meth:`route` after pre-checks.

        Separated so that :meth:`route` can wrap it in a clean ``try/finally``
        for :attr:`_pending` bookkeeping without duplicating the routing logic.

        Args:
            envelope: Pre-validated :class:`~nucleus.interfaces.synapse.MessageEnvelope`.
            task_type: Optional task-type key into :attr:`_routing_rules`.
            strategy: Optional strategy override.

        Returns:
            Same ``(success, result)`` contract as :meth:`route`.

        Raises:
            RuntimeError: If no candidate workers are available.
        """
        # 确定路由规则
        rule = None
        if task_type:
            rule = self.get_rule(task_type)

        # 如果没有找到规则，基于消息内容推断
        if not rule:
            rule = self._infer_rule(envelope)

        # 选择策略
        selected_strategy = strategy or rule.preferred_strategy if rule else self._default_strategy

        # 发现候选突触
        candidates = self._discover_candidates(envelope, rule)

        if not candidates:
            raise RuntimeError("no workers available for capability")

        # 按策略排序（传入 envelope 供 CAPABILITY_MATCH 使用）
        self._set_pending_envelope(envelope)
        sorted_candidates = self._sort_by_strategy(candidates, selected_strategy)
        self._clear_pending_envelope()

        # Extract required capabilities from envelope payload for per-worker
        # capability validation (guards against routing to incapable workers).
        required_capabilities: list[str] = envelope.payload.get("required_capabilities", []) or []

        # 尝试路由（带熔断器和重试）
        max_retries = rule.max_retries if rule else 2

        for attempt in range(max_retries + 1):
            for record in sorted_candidates:
                # 检查熔断器
                cb = self._get_circuit_breaker(record.synapse_id)
                if not cb.can_execute():
                    _log.debug(f"Circuit breaker OPEN for {record.synapse_id}, skipping")
                    continue

                # 验证工人能力匹配 — skip workers lacking required capabilities
                if not self._validate_worker_capabilities(
                    record.agent_card, required_capabilities
                ):
                    _log.debug(
                        "Skipping %s: missing required capabilities", record.synapse_id
                    )
                    continue

                # 尝试分发
                success, result = self._dispatch(record, envelope, rule)

                if success:
                    cb.record_success()
                    self.registry.record_task_result(record.synapse_id, True)
                    return True, result
                else:
                    cb.record_failure()
                    self.registry.record_task_result(record.synapse_id, False)
                    _log.warning(f"Dispatch failed to {record.synapse_id}, trying next")

            if attempt < max_retries:
                _log.info(f"Retry {attempt + 1}/{max_retries} for message {envelope.id}")
                retry_delay = min(0.5 * (2**attempt), 30.0)  # exponential backoff, max 30 s
                time.sleep(retry_delay)

        return False, {
            "status": "error",
            "error": "DISPATCH_FAILED",
            "message": "All synapses failed to process the task",
        }

    def _infer_rule(self, envelope: MessageEnvelope) -> RoutingRule | None:
        """基于 capability 模式推断路由规则。

        按模块级常量 ``_INFER_RULES`` 的顺序遍历，将每条规则的关键词与
        ``envelope.payload`` 中的 ``capabilities`` 列表和 ``content``
        字符串进行大小写不敏感匹配，第一次命中即返回对应策略的临时
        :class:`RoutingRule`。全部未匹配时退回默认策略。

        Args:
            envelope: 消息信封

        Returns:
            推断出的 :class:`RoutingRule`（``task_type="inferred"``），
            或基于默认策略构造的 RoutingRule。
        """
        payload = envelope.payload
        capabilities: list[str] = payload.get("capabilities", []) or []
        content = str(payload.get("content", "")).lower()
        # Merge capability tokens and content into a single search string
        cap_text = " ".join(c.lower() for c in capabilities)
        search_text = f"{cap_text} {content}"

        for keyword, strategy in _INFER_RULES:
            if keyword in search_text:
                return RoutingRule(
                    task_type="inferred",
                    required_capabilities=[],
                    min_eu_budget=0,
                    preferred_strategy=strategy,
                )

        # Fallback: match against registered task_type names in content
        for task_type, rule in self._routing_rules.items():
            if task_type in content:
                return rule

        # Ultimate default
        return RoutingRule(
            task_type="default",
            required_capabilities=[],
            min_eu_budget=0,
            preferred_strategy=self._default_strategy,
        )

    def _discover_candidates(
        self, envelope: MessageEnvelope, rule: RoutingRule | None
    ) -> list[SynapseRecord]:
        """发现候选突触"""
        eu_budget = envelope.eu_budget

        if rule:
            return self.registry.discover(
                required_capabilities=rule.required_capabilities,
                min_eu_budget=max(eu_budget, rule.min_eu_budget),
                only_healthy=True,
            )
        else:
            return self.registry.discover(min_eu_budget=eu_budget, only_healthy=True)

    def _sort_by_strategy(
        self, candidates: list[SynapseRecord], strategy: RoutingStrategy
    ) -> list[SynapseRecord]:
        """按策略排序候选突触"""
        if not candidates:
            return candidates

        if strategy == RoutingStrategy.COST_OPTIMIZED:
            return self._sort_by_cost_class(candidates, _COST_OPTIMIZED_ORDER)

        elif strategy == RoutingStrategy.PERFORMANCE:
            return self._sort_by_cost_class(candidates, _PERFORMANCE_ORDER)

        elif strategy == RoutingStrategy.ROUND_ROBIN:
            return sorted(candidates, key=lambda c: c.total_tasks)

        elif strategy == RoutingStrategy.EU_BUDGET:
            return sorted(candidates, key=lambda c: c.agent_card.max_eu_budget, reverse=True)

        elif strategy == RoutingStrategy.CAPABILITY_MATCH:
            required = set()
            pending = self._get_pending_envelope()
            if pending:
                required = set(pending.payload.get("required_capabilities", []))

            def _match_score(record: SynapseRecord) -> float:
                caps = set(record.agent_card.capabilities or [])
                if not required:
                    return 0.0
                return len(caps & required) / len(required)

            scored = sorted(candidates, key=_match_score, reverse=True)
            # Keep only candidates with >0 match when requirements are specified
            return [c for c in scored if not required or _match_score(c) > 0] or scored

        else:
            return candidates

    def _sort_by_cost_class(
        self, candidates: list[SynapseRecord], order: dict[str, int]
    ) -> list[SynapseRecord]:
        """Sort candidates by cost_class using the provided order mapping.

        Args:
            candidates: List of SynapseRecord to sort (must be non-empty).
            order:      Mapping of cost_class string → sort priority integer.
                        Unknown cost classes receive priority 999 (last).

        Returns:
            New sorted list; the original list is not mutated.
        """
        return sorted(candidates, key=lambda c: order.get(c.agent_card.cost_class, 999))

    def _dispatch(
        self, record: SynapseRecord, envelope: MessageEnvelope, rule: RoutingRule | None
    ) -> tuple[bool, dict[str, Any]]:
        """
        分发消息到突触

        Args:
            record: 突触记录
            envelope: 消息信封
            rule: 路由规则

        Returns:
            (success, result) 元组
        """
        synapse_id = record.synapse_id
        instance = record.instance

        # 更新状态为busy
        record.status = SynapseStatus.BUSY

        try:
            # 调用突触的accept方法
            receipt = instance.accept(envelope)

            if receipt.status == "ACCEPTED":
                return True, {
                    "status": "dispatched",
                    "synapse_id": synapse_id,
                    "receipt_id": receipt.envelope_id,
                    "estimated_eu": receipt.estimated_eu,
                }
            else:
                _log.warning(f"Synapse {synapse_id} rejected message: {receipt.reason}")
                return False, {"status": "rejected", "reason": receipt.reason}

        except TimeoutError as e:
            _log.warning(f"Dispatch timeout to {synapse_id}: {e}")
            return False, {"status": "error", "error": "TIMEOUT", "message": str(e)}
        except ConnectionError as e:
            _log.error(f"Dispatch connection error to {synapse_id}: {e}")
            return False, {"status": "error", "error": "CONNECTION_ERROR", "message": str(e)}
        except RuntimeError as e:
            _log.error(f"Dispatch runtime error to {synapse_id}: {e}")
            return False, {"status": "error", "error": "RUNTIME_ERROR", "message": str(e)}
        except Exception as e:
            _log.error(f"Dispatch unexpected error to {synapse_id}: {e}")
            return False, {"status": "error", "error": "UNEXPECTED_ERROR", "message": str(e)}
        finally:
            # 恢复状态
            record.status = SynapseStatus.HEALTHY

    def broadcast(
        self, envelope: MessageEnvelope, required_capabilities: list[str] = None
    ) -> dict[str, dict[str, Any]]:
        """
        广播消息到所有匹配突触

        Args:
            envelope: 消息信封
            required_capabilities: 必需能力列表；``None`` 时广播到所有健康突触。

        Returns:
            ``{synapse_id: result}`` 字典，每个 result 包含 ``status`` 字段；
            若无匹配突触则返回空字典。

        Raises:
            RuntimeError: 若底层 Worker 实现抛出未被 ``_dispatch`` 捕获的
                ``RuntimeError``（极罕见）。正常情况下 ``_dispatch`` 会将所有
                异常转换为 ``(False, {"status": "error", ...})`` 条目，不向上
                传播；调用方应检查各条目的 ``status`` 字段。
            TimeoutError: 若 Worker 在 ``_dispatch`` 调用期间触发超时异常且
                未被内部 except 子句覆盖（当前实现已捕获 ``TimeoutError``
                并作为失败条目记录，不传播）。
        """
        candidates = self.registry.discover(
            required_capabilities=required_capabilities, only_healthy=True
        )

        results = {}
        for record in candidates:
            success, result = self._dispatch(record, envelope, None)
            results[record.synapse_id] = result

        return results

    def get_routing_stats(self) -> dict[str, Any]:
        """Return a snapshot of current routing statistics.

        Aggregates circuit-breaker states, registered routing rules, registered
        synapse count, and the default strategy into a single dict suitable for
        health dashboards and observability tooling.

        Returns:
            Dict with keys:

            - ``routing_rules`` (list[str]): Registered task-type rule names.
            - ``circuit_breakers`` (dict): Per-synapse ``state`` and
              ``failure_count``.
            - ``registered_synapses`` (int): Number of synapses in the
              registry.
            - ``default_strategy`` (str): Name of the default routing strategy.
            - ``pending_envelopes`` (int): Number of currently in-flight
              envelopes tracked in :attr:`_pending`.
        """
        circuit_stats = {
            synapse_id: {"state": cb.state.value, "failure_count": cb.failure_count}
            for synapse_id, cb in self._circuit_breakers.items()
        }

        return {
            "routing_rules": list(self._routing_rules.keys()),
            "circuit_breakers": circuit_stats,
            "registered_synapses": len(self.registry.list_synapses()),
            "default_strategy": self._default_strategy.value,
            "pending_envelopes": len(self._pending),
        }


# 全局路由器实例
_global_router: SynapseRouter | None = None


def get_synapse_router(registry: SynapseRegistry = None) -> SynapseRouter:
    """Return (or create) the process-wide :class:`SynapseRouter` singleton.

    On first call a new ``SynapseRouter`` is created using *registry*
    (or the global ``SynapseRegistry`` if ``None``).  Subsequent calls ignore
    *registry* and return the existing instance.

    Args:
        registry: Optional :class:`~nucleus.Z_Microkernel.mesh.synapse.registry.SynapseRegistry`
            to wire into the router on first initialisation.

    Returns:
        The global :class:`SynapseRouter` instance.
    """
    global _global_router
    if _global_router is None:
        _global_router = SynapseRouter(registry)
    return _global_router
