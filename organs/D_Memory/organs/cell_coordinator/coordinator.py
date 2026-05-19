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
# Coordinator ≡ Module
# 内涵 ≝ {Coordinator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Coordinator)}
# 功能 ⊢ {Init_Coordinator, Execute_Coordinator, Validate_Coordinator}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

import asyncio
import logging
import threading
import time
from types import SimpleNamespace
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

from ..fact_graph import FactGraph
from ..smart_cache import SmartCacheManager
from .lesson_cache import LessonCache
from .models import CacheLevel, CacheVersion, CognitiveCell, QueryResult

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# CognitiveCellCoordinator - 主协调器
# ---------------------------------------------------------------------------


class CognitiveCellCoordinator(BaseMembrane):
    """
    认知细胞协调器 - K-P-B三元缓存系统核心

    职责:
    1. 协调L1 QueryCache、L2 LessonCache、L3 FactGraph
    2. 实现query_with_lessons()查询流程
    3. 实现coordinate_cognitive_loop()认知闭环

    约束:
    - 遵循LAYER_AUTHORITY, 不直接import Z-Core/Z-Microkernel
    - 所有跨域通信通过BOS-URI协议
    """

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/cell_coordinator.py")

        # L1: 高频查询缓存 (SmartCacheManager接受db_path=None)
        self.l1_cache = SmartCacheManager(db_path=db_path, max_size_mb=100)

        # L2: 教训缓存 (BOS-URI backed)
        self.l2_lessons = LessonCache(ttl=86400)

        # L3: 事实图谱 (FactGraph接受db_path=None)
        self.l3_fact_graph = FactGraph(db_path=db_path)

        # 认知循环协调器(延迟初始化)
        self._cognitive_loop = None
        self._committee_hall = None
        self._governance_router = None

        # ISC-4: 全局版本向量管理
        self._global_version: CacheVersion = CacheVersion()
        self._version_lock = threading.Lock()

        # ISC-20: 后台同步任务控制
        self._sync_task: asyncio.Task | None = None
        self._sync_running = False
        self._sync_interval = 60.0  # 60秒间隔

        _log.info(
            "[CognitiveCellCoordinator] Initialized: "
            "L1=QueryCache, L2=LessonCache(BOS-URI), L3=FactGraph"
        )

    # ------------------------------------------------------------------
    # ISC: 三级缓存一致性协议
    # ------------------------------------------------------------------

    # ISC-5: Write-through 策略 - 同步写入L3
    async def write_through_to_l3(
        self, key: str, value: object, level: CacheLevel, ttl: int = 600
    ) -> bool:
        """
        Write-through 缓存策略：写入L1/L2时同步写入L3

        Args:
            key: 缓存键
            value: 缓存值
            level: 当前写入层级
            ttl: 生存时间

        Returns:
            是否成功
        """
        try:
            # ISC-6, 7: L1/L2更新时立即更新L3
            with self._version_lock:
                self._global_version.increment(level)

            # 写入L3持久化存储
            # 这里简化为添加到fact_graph，实际应该根据数据类型选择存储方式
            if isinstance(value, dict):
                self.l3_fact_graph.add_fact(
                    sub=f"cache:{level.value}",
                    pred="stores",
                    obj=key,
                    metadata={
                        "value": value,
                        "ttl": ttl,
                        "version": self._global_version.to_dict(),
                    },
                )

            _log.debug(f"[CognitiveCell] Write-through to L3: {key} at {level.value}")
            return True

        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
            # ISC-8: 写入失败时回滚
            _log.error(f"[CognitiveCell] Write-through failed for {key}: {exc}")
            with self._version_lock:
                # 回滚版本号
                if level == CacheLevel.L1_QUERY:
                    self._global_version.l1_version -= 1
                elif level == CacheLevel.L2_LESSON:
                    self._global_version.l2_version -= 1
                elif level == CacheLevel.L3_FACT:
                    self._global_version.l3_version -= 1
            return False

    # ISC-9: 级联失效协议
    async def invalidate_cascading(
        self, key: str, source_level: CacheLevel, propagate_down: bool = True
    ) -> int:
        """
        级联失效：L3更新时失效L1/L2，L2更新时失效L1

        Args:
            key: 缓存键（不带前缀，方法会自动添加对应层级的前缀）
            source_level: 触发失效的层级
            propagate_down: 是否向下传播失效

        Returns:
            失效的条目数
        """
        invalidated_count = 0

        # ISC-12: 使用锁确保线程安全
        with self._version_lock:
            # ISC-10: L3更新时失效L1/L2
            if source_level == CacheLevel.L3_FACT:
                # 失效L1（添加"query:"前缀）
                try:
                    l1_key = f"query:{key}"
                    if self.l1_cache.get(l1_key) is not None:
                        if self.l1_cache.delete(l1_key):
                            invalidated_count += 1
                            _log.debug(f"[CognitiveCell] Invalidated L1 for key: {key}")
                except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
                    _log.warning(f"[CognitiveCell] L1 invalidation failed: {exc}")

                # 失效L2（L2不需要前缀）
                try:
                    if key in self.l2_lessons._local_cache:
                        del self.l2_lessons._local_cache[key]
                        invalidated_count += 1
                        _log.debug(f"[CognitiveCell] Invalidated L2 for key: {key}")
                except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
                    _log.warning(f"[CognitiveCell] L2 invalidation failed: {exc}")

            # ISC-11: L2更新时失效L1
            elif source_level == CacheLevel.L2_LESSON:
                try:
                    l1_key = f"query:{key}"
                    if self.l1_cache.get(l1_key) is not None:
                        if self.l1_cache.delete(l1_key):
                            invalidated_count += 1
                            _log.debug(f"[CognitiveCell] Invalidated L1 for key: {key}")
                except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
                    _log.warning(f"[CognitiveCell] L1 invalidation failed: {exc}")

        return invalidated_count

    # ISC-13-16: 版本向量管理
    def increment_version(self, level: CacheLevel) -> CacheVersion:
        """
        递增指定层级的版本号并持久化

        Args:
            level: 缓存层级

        Returns:
            更新后的版本向量
        """
        with self._version_lock:
            self._global_version.increment(level)

            # ISC-16: 持久化版本向量到L3
            try:
                version_dict = self._global_version.to_dict()
                self.l3_fact_graph.add_fact(
                    sub="cache_version", pred="current", obj="global", metadata=version_dict
                )
                _log.debug(f"[CognitiveCell] Version incremented: {level.value} -> {version_dict}")
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
                _log.warning(f"[CognitiveCell] Failed to persist version: {exc}")

            return self._global_version

    # ISC-17-20: 后台同步协程
    async def _background_sync_coordinator(self) -> None:
        """
        后台同步协程：定期检查版本一致性并修复

        每60秒检查一次所有缓存层级的版本一致性
        """
        while self._sync_running:
            try:
                # ISC-18: 每60秒检查一次
                await asyncio.sleep(self._sync_interval)

                # 获取L3中存储的版本向量
                version_facts = self.l3_fact_graph.query(
                    sub="cache_version", pred="current", obj="global"
                )

                if version_facts:
                    # 比较版本并修复不一致
                    stored_version = CacheVersion.from_dict(version_facts[0].get("metadata", {}))

                    if not self._global_version.is_consistent_with(stored_version):
                        # ISC-19: 发现不一致时自动修复（使用merge）
                        with self._version_lock:
                            self._global_version = self._global_version.merge(stored_version)
                            _log.info(
                                f"[CognitiveCell] Version inconsistency detected and fixed. "
                                f"Current: {self._global_version.to_dict()}"
                            )

            except asyncio.CancelledError:
                # ISC-20: 支持优雅停止
                _log.info("[CognitiveCell] Background sync task cancelled")
                break
            except (AttributeError, IndexError, OSError, RuntimeError, TypeError, ValueError) as exc:
                _log.error(f"[CognitiveCell] Background sync error: {exc}")

    async def start_background_sync(self) -> None:
        """启动后台同步任务"""
        if not self._sync_running:
            self._sync_running = True
            self._sync_task = asyncio.create_task(self._background_sync_coordinator())
            _log.info("[CognitiveCell] Background sync task started")

    async def stop_background_sync(self) -> None:
        """停止后台同步任务"""
        if self._sync_running:
            self._sync_running = False
            if self._sync_task:
                self._sync_task.cancel()
                try:
                    await self._sync_task
                except asyncio.CancelledError:
                    pass
            _log.info("[CognitiveCell] Background sync task stopped")

    # ISC-21-24: 零过期读取保证
    async def query_with_consistency_check(
        self, query: str, context: dict[str, Any] | None = None
    ) -> QueryResult:
        """
        带一致性检查的查询：确保不会读取到过期数据

        Args:
            query: 查询字符串
            context: 上下文

        Returns:
            QueryResult对象
        """
        start_time = time.time()
        context = context or {}

        # ISC-21: 读取前检查版本一致性
        current_version = self._global_version

        # 尝试从L1读取
        l1_result = self.l1_cache.get(f"query:{query}")
        if l1_result is not None:
            latency = (time.time() - start_time) * 1000

            # 如果版本一致，直接返回
            if not current_version.invalidated:
                return QueryResult(
                    found=True,
                    data=l1_result,
                    level=CacheLevel.L1_QUERY,
                    latency_ms=latency,
                    metadata={"source": "L1_QueryCache", "consistent": True},
                )

            # ISC-22: 发现过期数据时触发刷新
            _log.debug(f"[CognitiveCell] Stale data detected for query: {query}, refreshing...")
            try:
                # ISC-23: 使用写锁避免竞态
                async with self._get_write_lock():
                    # 从L2或L3重新获取数据
                    fresh_result = await self._fetch_fresh_data(query, context)
                    if fresh_result is not None:
                        # 更新L1缓存
                        self.l1_cache.set(f"query:{query}", fresh_result, ttl=300)
                        latency = (time.time() - start_time) * 1000
                        return QueryResult(
                            found=True,
                            data=fresh_result,
                            level=CacheLevel.L1_QUERY,
                            latency_ms=latency,
                            metadata={"source": "L1_QueryCache", "refreshed": True},
                        )
            except (
                AttributeError,
                ImportError,
                OSError,
                RuntimeError,
                TypeError,
                ValueError,
            ) as exc:
                # ISC-24: 刷新失败时返回陈旧数据并记录日志
                _log.warning(
                    f"[CognitiveCell] Refresh failed for {query}: {exc}, returning stale data"
                )
                return QueryResult(
                    found=True,
                    data=l1_result,
                    level=CacheLevel.L1_QUERY,
                    latency_ms=latency,
                    metadata={"source": "L1_QueryCache", "stale": True, "error": str(exc)},
                )

        # L1未命中，直接返回（不再继续查询，因为这是带一致性检查的查询）
        latency = (time.time() - start_time) * 1000
        return QueryResult(
            found=False,
            data=None,
            level=None,
            latency_ms=latency,
            metadata={"source": "None", "reason": "L1 cache miss"},
        )

    async def _fetch_fresh_data(self, query: str, context: dict[str, object]) -> object | None:
        """从L2或L3获取最新数据"""
        # 先尝试L2
        lesson = await self.l2_lessons.get(query)
        if lesson is not None:
            return lesson.solution

        # 最后尝试L3（如果L3实现了语义查询）
        # 目前L3语义查询尚未实现，返回None
        return None

    def _get_write_lock(self) -> object:
        """获取写锁（简化实现，实际应该使用asyncio.Lock）"""

        # 返回一个异步上下文管理器
        class SimpleLock:
            async def __aenter__(self) -> SimpleLock:
                return self

            async def __aexit__(self, *args: object) -> None:
                pass

        return SimpleLock()

    # ------------------------------------------------------------------
    # 三元缓存查询流程
    # ------------------------------------------------------------------

    async def query_with_lessons(
        self, query: str, context: dict[str, Any] | None = None
    ) -> QueryResult:
        """
        三元缓存查询: L1 → L2 → L3

        流程:
        1. 先查L1缓存 (TTL=5分钟, <1ms)
        2. 未命中则查L2教训库 (TTL=24小时, <10ms)
        3. 未命中则查L3 FactGraph (<100ms)
        4. 回填上层缓存

        Args:
            query: 查询字符串
            context: 上下文信息

        Returns:
            QueryResult对象
        """
        start_time = time.time()
        context = context or {}

        # Phase 1: L1 QueryCache
        _log.debug(f"[CognitiveCell] L1 cache query: {query}")
        l1_result = self.l1_cache.get(f"query:{query}")
        if l1_result is not None:
            latency = (time.time() - start_time) * 1000
            _log.debug(f"[CognitiveCell] L1 HIT: {query} ({latency:.2f}ms)")
            return QueryResult(
                found=True,
                data=l1_result,
                level=CacheLevel.L1_QUERY,
                latency_ms=latency,
                metadata={"source": "L1_QueryCache"},
            )

        # Phase 2: L2 LessonCache
        _log.debug(f"[CognitiveCell] L2 lesson query: {query}")
        lesson = await self.l2_lessons.get(query)
        if lesson is not None:
            # 提取解决方案
            solution = lesson.solution
            latency = (time.time() - start_time) * 1000

            # 回填L1缓存
            self.l1_cache.set(f"query:{query}", solution, ttl=300)

            _log.debug(f"[CognitiveCell] L2 HIT: {query} ({latency:.2f}ms)")
            return QueryResult(
                found=True,
                data=solution,
                level=CacheLevel.L2_LESSON,
                latency_ms=latency,
                metadata={
                    "source": "L2_LessonCache",
                    "lesson_id": lesson.lesson_id,
                    "effectiveness": lesson.effectiveness_score,
                },
            )

        # Phase 3: L3 FactGraph
        _log.debug(f"[CognitiveCell] L3 fact graph query: {query}")
        # Stub: FactGraph semantic query deferred
        # 目前先返回空结果,等待FactGraph语义查询接口
        latency = (time.time() - start_time) * 1000

        _log.debug(f"[CognitiveCell] L3 MISS: {query} ({latency:.2f}ms)")
        return QueryResult(
            found=False,
            data=None,
            level=CacheLevel.L3_FACT,
            latency_ms=latency,
            metadata={"source": "L3_FactGraph", "reason": "Not implemented yet"},
        )

    # ------------------------------------------------------------------
    # 认知闭环协调
    # ------------------------------------------------------------------

    async def coordinate_cognitive_loop(
        self, observation: dict[str, Any], roles: list[str] | None = None
    ) -> dict[str, Any]:
        """
        协调认知闭环: CognitiveLoop + CommitteeHall

        流程:
        1. 运行完整CognitiveLoop迭代 (observe→think→act→learn)
        2. 提取关键决策和教训
        3. 存储教训到L2缓存

        Args:
            observation: 观察数据
            roles: 参与审议的角色列表 (保留参数以兼容,暂未使用)

        Returns:
            闭环执行结果
        """
        if roles is None:
            roles = ["@Builder", "@Devil", "@Sage"]

        result = {
            "observation": observation,
            "iteration": None,
            "decisions": [],
            "lessons_learned": [],
        }

        try:
            self._validate_cognitive_loop_observation(observation)
        except ValueError as exc:
            self._record_cognitive_loop_error(result, exc, "observation_validation")
            return result

        try:
            router = self._get_governance_router()
        except RuntimeError as exc:
            self._record_cognitive_loop_error(result, exc, "router_init")
            return result

        try:
            route_result = await router.call(
                "bos://governance/cognitive_loop/run_iteration",
                {"observation": observation},
            )
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
            self._record_cognitive_loop_error(result, exc, "route_call")
            return result

        try:
            validated_route_result = self._coerce_cognitive_route_result(route_result)
        except (RuntimeError, TypeError, ValueError) as exc:
            self._record_cognitive_loop_error(result, exc, "route_response")
            return result

        try:
            iteration = self._coerce_cognitive_iteration(validated_route_result["iteration"])
        except (AttributeError, TypeError, ValueError) as exc:
            self._record_cognitive_loop_error(result, exc, "iteration_validation")
            return result

        result["iteration"] = iteration

        # 提取决策 (从ACT阶段输出)
        act_outputs = iteration.outputs.get("act", {})
        if act_outputs:
            result["decisions"].append(
                {
                    "action": act_outputs.get("action"),
                    "mode": act_outputs.get("mode"),
                }
            )

        # 提取教训 (从LEARN阶段输出)
        learn_outputs = iteration.outputs.get("learn", {})
        retrospective_id = learn_outputs.get("retrospective_id")
        if retrospective_id:
            result["lessons_learned"].append(
                {
                    "retrospective_id": retrospective_id,
                    "action": learn_outputs.get("action_recorded"),
                }
            )

        _log.info(
            f"[CognitiveCell] Cognitive loop completed: "
            f"iteration_id={iteration.id}, "
            f"{len(result['decisions'])} decisions, "
            f"{len(result['lessons_learned'])} lessons"
        )

        return result

    async def _deliberate_with_committee(
        self, committee_hall: object, observation: dict[str, object], roles: list[str]
    ) -> dict[str, object]:
        """
        通过CommitteeHall进行多角色审议

        Args:
            committee_hall: CommitteeHall实例
            observation: 观察数据
            roles: 参与角色

        Returns:
            审议结果
        """
        # Stub: RFC submission via BOS-URI governance seam deferred
        # 当前保留占位输出，避免 D-Memory 直接依赖 D-Governance 实现。
        return {
            "decisions": [
                {"role": role, "vote": "approve", "comment": f"stub deliberation for {role}; wire BOS-URI governance for real consensus"}
                for role in roles
            ],
            "consensus": "unanimous",
        }

    def _get_cognitive_loop(self) -> None:
        raise RuntimeError(
            "Direct CognitiveLoop access is deprecated; use the governance BOS-URI route."
        )

    def _get_committee_hall(self) -> None:
        raise NotImplementedError(
            "CommitteeHall integration is deferred until a BOS-URI governance seam is implemented."
        )

    def _get_governance_router(self) -> object:
        """获取 governance BOS-URI router(延迟初始化)."""
        if self._governance_router is None:
            try:
                from nucleus.Z_Microkernel.organs.uri_router import get_router

                router = get_router()
            except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
                raise RuntimeError(
                    f"Cannot initialize governance router; details: {exc}"
                ) from exc
            if router is None or not hasattr(router, "call"):
                raise RuntimeError(
                    "Cannot initialize governance router; resolved router is missing call()."
                )
            self._governance_router = router
        return self._governance_router

    @staticmethod
    def _validate_cognitive_loop_observation(observation: object) -> None:
        if not isinstance(observation, dict) or not observation:
            raise ValueError("observation must be a non-empty dict")

    @staticmethod
    def _coerce_cognitive_route_result(route_result: object) -> dict[str, object]:
        if not isinstance(route_result, dict):
            raise TypeError("governance cognitive loop route must return a dict")
        if route_result.get("status") != "success":
            raise RuntimeError(
                route_result.get("message", "governance cognitive loop route failed")
            )
        if "iteration" not in route_result:
            raise ValueError("governance cognitive loop route result must include iteration")
        return route_result

    @staticmethod
    def _coerce_cognitive_iteration(iteration_payload: object) -> SimpleNamespace:
        if not isinstance(iteration_payload, dict):
            raise TypeError("governance cognitive loop iteration payload must be a dict")
        iteration_id = iteration_payload.get("id")
        if not isinstance(iteration_id, str) or not iteration_id:
            raise ValueError(
                "governance cognitive loop iteration payload must include a non-empty id"
            )

        outputs = iteration_payload.get("outputs")
        if not isinstance(outputs, dict):
            raise TypeError("governance cognitive loop iteration outputs must be a dict")
        if not isinstance(outputs.get("act"), dict):
            raise ValueError(
                "governance cognitive loop iteration outputs must include an act dict"
            )
        if not isinstance(outputs.get("learn"), dict):
            raise ValueError(
                "governance cognitive loop iteration outputs must include a learn dict"
            )

        return SimpleNamespace(**iteration_payload)

    @staticmethod
    def _classify_cognitive_loop_error(exc: Exception) -> str:
        if isinstance(exc, RuntimeError):
            return "runtime_error"
        if isinstance(exc, ValueError):
            return "value_error"
        if isinstance(exc, TypeError):
            return "type_error"
        if isinstance(exc, ImportError):
            return "import_error"
        if isinstance(exc, AttributeError):
            return "attribute_error"
        if isinstance(exc, OSError):
            return "os_error"
        return "unexpected_error"

    def _record_cognitive_loop_error(
        self,
        result: dict[str, Any],
        exc: Exception,
        error_source: str,
    ) -> None:
        _log.error("[CognitiveCell] Cognitive loop error (%s): %s", error_source, exc)
        result["error"] = str(exc)
        result["error_type"] = self._classify_cognitive_loop_error(exc)
        result["error_source"] = error_source

    # ------------------------------------------------------------------
    # 认知细胞操作
    # ------------------------------------------------------------------

    async def coordinate_cells(
        self, operation: str, cells: list[CognitiveCell]
    ) -> list[CognitiveCell]:
        """
        协调认知细胞操作

        支持的操作:
        - "merge": 细胞融合
        - "split": 细胞分裂
        - "mutate": 细胞突变
        - "apoptosis": 细胞死亡

        Args:
            operation: 操作类型
            cells: 认知细胞列表

        Returns:
            操作结果细胞列表
        """
        if operation == "merge":
            return await self._merge_cells(cells)
        elif operation == "split":
            return await self._split_cells(cells)
        elif operation == "mutate":
            return await self._mutate_cells(cells)
        elif operation == "apoptosis":
            return await self._apoptosis_cells(cells)
        else:
            raise ValueError(f"Unknown operation: {operation}")

    async def _merge_cells(self, cells: list[CognitiveCell]) -> list[CognitiveCell]:
        """细胞融合: cell₁ ⊕ cell₂ → cell₃"""
        if len(cells) < 2:
            return cells

        # 简化实现: 合并知识,平均模式,连接行为
        merged_knowledge = {}
        merged_pattern = []
        merged_behavior = []

        for cell in cells:
            merged_knowledge.update(cell.knowledge)
            merged_pattern.extend(cell.pattern)
            merged_behavior.extend(cell.behavior)

        merged_cell = CognitiveCell(
            knowledge=merged_knowledge, pattern=merged_pattern, behavior=merged_behavior
        )
        return [merged_cell]

    async def _split_cells(self, cells: list[CognitiveCell]) -> list[CognitiveCell]:
        """细胞分裂: cell / n → {cell₁, ..., cellₙ}"""
        result = []
        for cell in cells:
            # 简化实现: 按行为序列切分
            n = max(2, len(cell.behavior) // 2)
            for i in range(n):
                split_cell = CognitiveCell(
                    knowledge=cell.knowledge.copy(),
                    pattern=cell.pattern.copy(),
                    behavior=cell.behavior[i::n],
                )
                result.append(split_cell)
        return result

    async def _mutate_cells(self, cells: list[CognitiveCell]) -> list[CognitiveCell]:
        """细胞突变: mutate(cell, context) → cell'"""
        # Stub: mutation logic deferred
        return cells

    async def _apoptosis_cells(self, cells: list[CognitiveCell]) -> list[CognitiveCell]:
        """细胞死亡: apoptosis(cell) → ∅"""
        # Stub: apoptosis logic deferred
        return []


# ---------------------------------------------------------------------------
# 全局单例
# ---------------------------------------------------------------------------

_global_coordinator: CognitiveCellCoordinator | None = None


def get_cell_coordinator() -> CognitiveCellCoordinator:
    """获取全局CognitiveCellCoordinator实例"""
    global _global_coordinator
    if _global_coordinator is None:
        _global_coordinator = CognitiveCellCoordinator()
    return _global_coordinator
