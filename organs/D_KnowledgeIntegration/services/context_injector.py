from __future__ import annotations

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
# Context Injector ≡ Module
# 内涵 ≝ {Context, Injector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ContextInjector)}
# 功能 ⊢ {Context_Injector, Init_Context, Validate_Injector}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
HarvestContextInjector — 将收割知识注入 Agent 任务 Prompt

实现 IEnhancedContextInjector 接口，从 FactGraph 检索相关知识
并构建高保真上下文，供 D-Execution 的任务编排使用。
"""


import asyncio
import json
import logging
import threading
import time
from datetime import UTC, datetime

from organs.D_KnowledgeIntegration.core.interfaces import (
    IEnhancedContextInjector,
    IKnowledgeQueryService,
    get_freshness_manager,
    get_knowledge_query_service,
)

_log = logging.getLogger(__name__)

# Maximum triples to inject to avoid prompt bloat
_MAX_INJECT_TRIPLES = 20
# Maximum prompt section length (chars)
_MAX_KNOWLEDGE_SECTION = 2000

# Degradation configuration
_MAX_RETRY_COUNT = 3
_RETRY_INTERVAL_MS = 100
_DEGRADED_MODE_CHECK_INTERVAL = 30.0  # seconds between health checks when degraded


class _NoOpKnowledgeQueryService(IKnowledgeQueryService):
    async def query_knowledge(
        self,
        query: str,
        query_type: str = "semantic",
        limit: int = 100,
        min_quality: float = 0.6,
        time_window_hours: int | None = None,
    ) -> list:
        return []

    async def semantic_search(
        self, query_text: str, limit: int = 100, time_window_hours: int | None = None
    ) -> list:
        return []

    def get_query_stats(self) -> dict:
        return {}


class _NoOpFreshnessManager:
    def is_fresh(self, subject: str, category: str = "default") -> bool:  # noqa: ARG002
        return True

    def filter_by_time_window(self, triples: list, hours: int) -> list:  # noqa: ARG002
        return triples

    def get_freshness_stats(self) -> dict:
        return {}


class HarvestContextInjector(IEnhancedContextInjector):
    """
    将 D-Harvest 收割的知识注入任务 Prompt。

    工作流:
    1. 根据 persona + task_msg 推导知识查询
    2. 从 FactGraph 检索相关三元组（带降级保护）
    3. 按时效性过滤
    4. 格式化为 Prompt 片段并注入

    降级策略 (v2.0.0):
    - Level 1: 重试3次，间隔100ms
    - Level 2: 降级到基础prompt（无知识增强）
    - Level 3: 定期检测FactGraph恢复
    """

    def __init__(self, factgraph: object) -> None:
        self._factgraph = factgraph
        try:
            self._query_service = get_knowledge_query_service(factgraph)
            self._freshness = get_freshness_manager(factgraph)
        except (ImportError, RuntimeError, ValueError, KeyError) as exc:
            _log.warning(
                "HarvestContextInjector: falling back to no-op services because registry resolution failed: %s",
                exc,
            )
            self._query_service = _NoOpKnowledgeQueryService()
            self._freshness = _NoOpFreshnessManager()
        self._inject_count = 0

        # 降级相关属性
        self._health_checker = None  # 延迟加载
        self._degraded_mode = False
        self._degraded_since = 0.0
        self._retry_count = 0
        self._fallback_cache: dict[str, list] = {}  # 降级期间的简单缓存
        self._lock = threading.Lock()
        self._last_health_check = 0.0

        # 延迟加载健康检查器
        self._init_health_checker()

    def _init_health_checker(self) -> None:
        """初始化健康检查器（延迟加载）"""
        try:
            from organs.D_Memory.organs.fact_graph_health import (
                get_fact_graph_health_checker,
            )

            self._health_checker = get_fact_graph_health_checker(self._factgraph)
            _log.info("HarvestContextInjector: health checker initialized")
        except ImportError:
            _log.warning("HarvestContextInjector: health checker not available")

    async def inject_harvest_context(
        self,
        persona: str,
        task_msg: dict,
        workspace_path: str,
        knowledge_query: str | None = None,
    ) -> str:
        """生成包含 Harvest 知识的高保真提示。"""
        t0 = time.monotonic()
        triple_count = 0
        error_msg = ""

        try:
            # 1. 检查健康状态（带缓存）
            is_healthy = await self._check_factgraph_health_async()

            if not is_healthy:
                _log.warning(
                    "HarvestContextInjector: FactGraph unhealthy, using degraded mode"
                )
                self._enter_degraded_mode()

            # 2. Build knowledge query from task context
            query = knowledge_query or self._derive_query(persona, task_msg)
            if not query:
                prompt = self._build_prompt(persona, task_msg, workspace_path, [])
            else:
                # 3. Retrieve relevant knowledge (with retry and degradation)
                triples = await self._retrieve_knowledge_with_retry(query)
                triple_count = len(triples)

                # 4. Filter by freshness
                fresh_triples = self._filter_fresh(triples)

                # 5. 如果在降级模式且成功获取数据，尝试退出降级模式
                if self._degraded_mode and fresh_triples:
                    self._exit_degraded_mode()

                # 6. Build enhanced prompt
                prompt = self._build_prompt(persona, task_msg, workspace_path, fresh_triples)

            elapsed_ms = (time.monotonic() - t0) * 1000
            self._inject_count += 1

            # 结构化日志记录
            self._log_injection(
                success=True,
                duration_ms=elapsed_ms,
                triple_count=triple_count,
                persona=persona,
            )

            _log.info(
                "ContextInjector: injected %d triples in %.1fms (degraded=%s, total injections: %d)",
                triple_count,
                elapsed_ms,
                self._degraded_mode,
                self._inject_count,
            )
            return prompt

        except (OSError, ValueError, KeyError, RuntimeError, TypeError) as exc:
            elapsed_ms = (time.monotonic() - t0) * 1000
            error_msg = str(exc)

            # 记录失败日志
            self._log_injection(
                success=False,
                duration_ms=elapsed_ms,
                triple_count=triple_count,
                error_message=error_msg,
                persona=persona,
            )

            _log.error(f"ContextInjector: injection failed after {elapsed_ms:.1f}ms: {exc}")
            raise

    async def _check_factgraph_health_async(self) -> bool:
        """异步检查FactGraph健康状态（带缓存）"""
        if self._health_checker is None:
            return True  # 无健康检查器时默认健康

        now = time.time()
        with self._lock:
            # 缓存有效期内的检查
            if now - self._last_health_check < 5.0:  # 5秒缓存
                return not self._degraded_mode

        # 执行实际检查
        is_healthy = self._health_checker.is_healthy()

        with self._lock:
            self._last_health_check = now
            if not is_healthy and self._degraded_mode:
                # 在降级模式中，定期尝试强制重新检查
                if now - self._degraded_since > _DEGRADED_MODE_CHECK_INTERVAL:
                    is_healthy = self._health_checker.force_recheck()

        return is_healthy

    async def _retrieve_knowledge_with_retry(self, query: str) -> list:
        """带重试的知识检索（Level 1降级策略）

        Args:
            query: 知识查询字符串

        Returns:
            检索到的三元组列表，失败时返回空列表
        """
        self._retry_count = 0

        for attempt in range(_MAX_RETRY_COUNT):
            try:
                results = await self._query_service.query_knowledge(
                    query=query,
                    query_type="semantic",
                    limit=_MAX_INJECT_TRIPLES,
                    time_window_hours=168,  # Last 7 days
                )

                # 重试成功，重置计数
                if attempt > 0:
                    _log.info(
                        "HarvestContextInjector: knowledge retrieval succeeded on attempt %d",
                        attempt + 1,
                    )

                return results

            except (
                ImportError,
                AttributeError,
                TypeError,
                ValueError,
                OSError,
                RuntimeError,
            ) as exc:
                self._retry_count += 1
                _log.warning(
                    "Knowledge retrieval attempt %d failed: %s",
                    attempt + 1,
                    exc,
                )

                # 最后一次尝试失败，不再重试
                if attempt < _MAX_RETRY_COUNT - 1:
                    # 等待重试间隔
                    await asyncio.sleep(_RETRY_INTERVAL_MS / 1000.0)
                else:
                    _log.error(
                        "HarvestContextInjector: all %d retrieval attempts failed",
                        _MAX_RETRY_COUNT,
                    )

        # 所有重试都失败，返回空列表
        return []

    def _enter_degraded_mode(self) -> None:
        """进入降级模式（Level 2降级策略）"""
        with self._lock:
            if not self._degraded_mode:
                self._degraded_mode = True
                self._degraded_since = time.time()
                _log.warning(
                    "HarvestContextInjector: ENTERING DEGRADED MODE - no knowledge enhancement"
                )

    def _exit_degraded_mode(self) -> None:
        """退出降级模式，恢复正常知识注入"""
        with self._lock:
            if self._degraded_mode:
                degraded_duration = time.time() - self._degraded_since
                self._degraded_mode = False
                self._degraded_since = 0.0
                _log.info(
                    "HarvestContextInjector: EXITING DEGRADED MODE after %.1fs - knowledge injection restored",
                    degraded_duration,
                )

    def _log_injection(
        self,
        success: bool,
        duration_ms: float,
        triple_count: int = 0,
        error_message: str = "",
        persona: str = "",
    ) -> None:
        """记录结构化注入日志"""
        log_entry = {
            "timestamp": datetime.now(UTC).isoformat(),
            "operation": "inject_context",
            "status": "success" if success else "failure",
            "duration_ms": round(duration_ms, 2),
            "triple_count": triple_count,
            "error": error_message,
            "persona": persona,
        }
        _log.info(json.dumps(log_entry, ensure_ascii=False))

    def _derive_query(self, persona: str, task_msg: dict) -> str:
        """从 persona 和任务消息推导知识查询关键词。"""
        parts: list[str] = []
        if persona:
            parts.append(persona)
        content = task_msg.get("content", "")
        if isinstance(content, str) and content:
            # Extract first 100 chars as search context
            parts.append(content[:100])
        task_type = task_msg.get("type", "")
        if task_type:
            parts.append(task_type)
        return " ".join(parts).strip()

    async def _retrieve_knowledge(self, query: str) -> list[tuple]:
        """从 FactGraph 检索相关三元组。"""
        try:
            results = await self._query_service.query_knowledge(
                query=query,
                query_type="semantic",
                limit=_MAX_INJECT_TRIPLES,
                time_window_hours=168,  # Last 7 days
            )
            return results
        except (ImportError, AttributeError, TypeError, ValueError, OSError, RuntimeError) as exc:
            _log.warning("Knowledge retrieval failed (degrading gracefully): %s", exc)
            return []

    def _filter_fresh(self, triples: list) -> list:
        """过滤掉过时的知识三元组。"""
        fresh = []
        for t in triples:
            subject = t.subject if hasattr(t, "subject") else (t[0] if t else "")
            try:
                if self._freshness.is_fresh(str(subject)):
                    fresh.append(t)
            except (AttributeError, TypeError, ValueError, KeyError):
                # On freshness check failure, include the triple
                fresh.append(t)
        return fresh[:_MAX_INJECT_TRIPLES]

    def _build_prompt(
        self,
        persona: str,
        task_msg: dict,
        workspace_path: str,
        triples: list,
    ) -> str:
        """构建包含知识上下文的完整 Prompt。"""
        sections: list[str] = []

        # Role section
        if persona:
            sections.append(f"## Role\nYou are: {persona}")

        # Task section
        content = task_msg.get("content", "")
        if content:
            sections.append(f"## Task\n{content}")

        # Workspace context
        if workspace_path:
            sections.append(f"## Workspace\nPath: {workspace_path}")

        sections.append(self._build_memory_mount_section(workspace_path))

        # Knowledge context (from Harvest)
        if triples:
            knowledge_lines = ["## Relevant Knowledge (from D-Harvest)"]
            for t in triples:
                if hasattr(t, "subject"):
                    line = f"- {t.subject} → {t.predicate} → {t.obj}"
                elif isinstance(t, (tuple, list)) and len(t) >= 3:
                    line = f"- {t[0]} → {t[1]} → {t[2]}"
                else:
                    line = f"- {t}"
                knowledge_lines.append(line)
                if len("\n".join(knowledge_lines)) > _MAX_KNOWLEDGE_SECTION:
                    break
            sections.append("\n".join(knowledge_lines))
        elif self._degraded_mode:
            # 降级模式提示
            sections.append(
                "## Knowledge Status\n(Knowledge enhancement temporarily unavailable - using base prompt)"
            )

        # Task metadata
        meta = {k: v for k, v in task_msg.items() if k != "content" and v}
        if meta:
            sections.append(
                f"## Context\n```json\n{json.dumps(meta, ensure_ascii=False, indent=2)}\n```"
            )

        return "\n\n".join(sections)

    def _build_memory_mount_section(self, workspace_path: str) -> str:
        """Describe the default mount policy used for context injection."""
        scope = workspace_path or "runtime"
        return (
            "## Memory Mounts\n"
            f"- runtime mount: view ({scope})\n"
            "- shared mount: view (task-scoped)\n"
            "- knowledge mount: view (harvest-enhanced)"
        )

    def get_stats(self) -> dict:
        """返回注入统计（包含降级状态）。"""
        degraded_duration = 0.0
        if self._degraded_mode:
            degraded_duration = time.time() - self._degraded_since

        return {
            "total_injections": self._inject_count,
            "degraded_mode": self._degraded_mode,
            "degraded_duration_seconds": degraded_duration,
            "last_retry_count": self._retry_count,
            "health_checker_available": self._health_checker is not None,
        }


def get_context_injector(factgraph: object | None = None) -> HarvestContextInjector:
    """工厂函数：获取 HarvestContextInjector 实例。"""
    if factgraph is None:
        try:
            import importlib

            _fg_mod = importlib.import_module("organs.D_Memory.organs.fact_graph")
            factgraph = _fg_mod.FactGraph()
        except (ImportError, AttributeError):
            return HarvestContextInjector(None)
    return HarvestContextInjector(factgraph)
