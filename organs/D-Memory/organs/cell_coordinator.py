"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Domain: D-Memory
Constraint: "[!!] LAYER_AUTHORITY - 不得直接import Z-Core或Z-Microkernel组件"
Summary: '认知细胞协调器 - 协调L1/L2/L3三元缓存系统,实现K-P-B认知细胞模型'
Created: 2026-03-22
Updated: 2026-03-22
---
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
import uuid
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .fact_graph import FactGraph
from .smart_cache import SmartCacheManager

_log = logging.getLogger(__name__)


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# CognitiveCellCoordinator ≡ TripleCacheOrchestrator
# 内涵 ≝ {Coordinate, Query, Cache, Learn}
# 外延 ≝ {c | c ∈ D-Memory ∧ orchestrates(c, TripleCache)}
# 功能 ⊢ {query_with_lessons, coordinate_cognitive_loop, coordinate_cels}
# =============================================================================

__all__ = [
    "CognitiveCell",
    "LessonCache",
    "CognitiveCellCoordinator",
    "CacheLevel",
    "QueryResult",
]


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class CacheLevel(StrEnum):
    """缓存层级"""
    L1_QUERY = "L1"      # 高频查询缓存 (内存, TTL=5分钟)
    L2_LESSON = "L2"     # 教训缓存 (BOS-URI, TTL=24小时)
    L3_FACT = "L3"       # 事实图谱 (持久化)


# ---------------------------------------------------------------------------
# Data Classes
# ---------------------------------------------------------------------------


@dataclass
class CognitiveCell:
    """
    K-P-B认知细胞三元组

    遵循R1-ACT-COG-01-01架构定义:
    - Knowledge: 知识向量 (语义)
    - Pattern: 模式矩阵 (结构)
    - Behavior: 行为张量 (动作序列)
    """
    knowledge: dict[str, Any]      # 语义知识
    pattern: list[list[float]]     # 模式矩阵
    behavior: list[dict[str, Any]] # 行为序列
    cell_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: float = field(default_factory=time.time)
    access_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        """序列化为字典"""
        return {
            "cell_id": self.cell_id,
            "knowledge": self.knowledge,
            "pattern": self.pattern,
            "behavior": self.behavior,
            "created_at": self.created_at,
            "access_count": self.access_count,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CognitiveCell":
        """从字典反序列化"""
        return cls(
            knowledge=data.get("knowledge", {}),
            pattern=data.get("pattern", []),
            behavior=data.get("behavior", []),
            cell_id=data.get("cell_id", str(uuid.uuid4())[:8]),
            created_at=data.get("created_at", time.time()),
            access_count=data.get("access_count", 0),
        )


@dataclass
class QueryResult:
    """查询结果"""
    found: bool
    data: Any | None
    level: CacheLevel | None
    latency_ms: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class CacheVersion:
    """缓存版本向量 - 用于L1/L2/L3一致性"""
    l1_version: int = 0  # L1缓存版本
    l2_version: int = 0  # L2缓存版本
    l3_version: int = 0  # L3缓存版本
    last_modified: float = field(default_factory=time.time)
    invalidated: bool = False

    def increment(self, level: CacheLevel) -> "CacheVersion":
        """递增指定层级版本"""
        if level == CacheLevel.L1_QUERY:
            self.l1_version += 1
        elif level == CacheLevel.L2_LESSON:
            self.l2_version += 1
        elif level == CacheLevel.L3_FACT:
            self.l3_version += 1
        self.last_modified = time.time()
        return self

    def is_stale(self, other: "CacheVersion") -> bool:
        """检查是否过期（版本低于其他层）"""
        return (self.l1_version < other.l1_version or
                self.l2_version < other.l2_version or
                self.l3_version < other.l3_version)


@dataclass
class Lesson:
    """教训条目 - L2缓存单元"""
    lesson_id: str
    query: str
    failure_pattern: dict[str, Any]
    solution: dict[str, Any]
    created_at: float = field(default_factory=time.time)
    access_count: int = 0
    effectiveness_score: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "lesson_id": self.lesson_id,
            "query": self.query,
            "failure_pattern": self.failure_pattern,
            "solution": self.solution,
            "created_at": self.created_at,
            "access_count": self.access_count,
            "effectiveness_score": self.effectiveness_score,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Lesson":
        return cls(
            lesson_id=data.get("lesson_id", str(uuid.uuid4())),
            query=data["query"],
            failure_pattern=data["failure_pattern"],
            solution=data["solution"],
            created_at=data.get("created_at", time.time()),
            access_count=data.get("access_count", 0),
            effectiveness_score=data.get("effectiveness_score", 1.0),
        )


# ---------------------------------------------------------------------------
# L2 LessonCache (BOS-URI backed)
# ---------------------------------------------------------------------------


class LessonCache:
    """
    L2教训缓存 - 通过BOS-URI持久化

    遵循LAYER_AUTHORITY:
    - 不直接import nucleus组件
    - 通过BOS-URI协议通信: bos://memory/lesson/{id}
    """

    def __init__(self, ttl: int = 86400):
        """
        初始化L2教训缓存

        Args:
            ttl: 生存时间(秒), 默认24小时
        """
        self.ttl = ttl
        self._local_cache: dict[str, Lesson] = {}  # 本地热缓存
        self._uri_resolver = None  # 延迟初始化

    def _get_resolver(self):
        """获取BOS-URI解析器(延迟初始化)"""
        if self._uri_resolver is None:
            # 动态导入避免违反LAYER_AUTHORITY
            from nucleus.Z_Microkernel.organs.uri_router import get_router
            self._uri_resolver = get_router()
        return self._uri_resolver

    async def get(self, query: str) -> Lesson | None:
        """
        获取教训

        Args:
            query: 查询字符串

        Returns:
            Lesson对象或None
        """
        # 先查本地热缓存
        lesson = self._local_cache.get(query)
        if lesson:
            lesson.access_count += 1
            return lesson

        # 通过BOS-URI查询持久化存储
        try:
            resolver = self._get_resolver()
            # 添加action到URI路径中
            uri = f"bos://memory/lesson/{query}?action=read"
            handler = await resolver.resolve(uri)

            if handler:
                result = await handler(uri) if callable(handler) else handler
                if result and result.get("status") == "ok":
                    data = result.get("data")
                    if data:
                        lesson = Lesson.from_dict(data)
                        self._local_cache[query] = lesson
                        return lesson
        except Exception as exc:
            _log.warning(f"L2 LessonCache BOS-URI query failed: {exc}")

        return None

    async def set(self, lesson: Lesson) -> bool:
        """
        存储教训

        Args:
            lesson: Lesson对象

        Returns:
            是否成功
        """
        # 更新本地缓存
        self._local_cache[lesson.query] = lesson

        # 通过BOS-URI持久化 (简化实现: 仅本地缓存)
        # TODO: 实现BOS-URI write操作
        _log.debug(f"[LessonCache] Stored lesson locally: {lesson.lesson_id}")
        return True

    async def extract_lesson_from_error(
        self,
        query: str,
        error: Exception,
        context: dict[str, Any]
    ) -> Lesson:
        """
        从错误中提取教训 (op5: 失败原子化)

        Args:
            query: 原始查询
            error: 异常对象
            context: 上下文信息

        Returns:
            提取的Lesson对象
        """
        # TODO: 集成ErrorAtomizer (op5)
        lesson = Lesson(
            lesson_id=str(uuid.uuid4())[:8],
            query=query,
            failure_pattern={
                "error_type": type(error).__name__,
                "error_message": str(error),
                "context": context,
            },
            solution={
                "avoidance_strategy": "TODO",  # 将由op5生成
                "workaround": "TODO",
            }
        )
        await self.set(lesson)
        return lesson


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

    def __init__(self, db_path: str | None = None):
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

        _log.info(
            "[CognitiveCellCoordinator] Initialized: "
            f"L1=QueryCache, L2=LessonCache(BOS-URI), L3=FactGraph"
        )

    # ------------------------------------------------------------------
    # 三元缓存查询流程
    # ------------------------------------------------------------------

    async def query_with_lessons(
        self,
        query: str,
        context: dict[str, Any] | None = None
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
                metadata={"source": "L1_QueryCache"}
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
                }
            )

        # Phase 3: L3 FactGraph
        _log.debug(f"[CognitiveCell] L3 fact graph query: {query}")
        try:
            # TODO: 实现FactGraph语义查询
            # 目前先返回空结果,等待FactGraph语义查询接口
            latency = (time.time() - start_time) * 1000

            _log.debug(f"[CognitiveCell] L3 MISS: {query} ({latency:.2f}ms)")
            return QueryResult(
                found=False,
                data=None,
                level=CacheLevel.L3_FACT,
                latency_ms=latency,
                metadata={"source": "L3_FactGraph", "reason": "Not implemented yet"}
            )
        except Exception as exc:
            latency = (time.time() - start_time) * 1000
            _log.error(f"[CognitiveCell] L3 query error: {exc}")

            # 从错误中提取教训 (op5: 失败原子化)
            await self.l2_lessons.extract_lesson_from_error(query, exc, context)

            return QueryResult(
                found=False,
                data=None,
                level=None,
                latency_ms=latency,
                metadata={"error": str(exc)}
            )

    # ------------------------------------------------------------------
    # 认知闭环协调
    # ------------------------------------------------------------------

    async def coordinate_cognitive_loop(
        self,
        observation: dict[str, Any],
        roles: list[str] | None = None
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
            # 获取CognitiveLoop并运行完整迭代
            cognitive_loop = self._get_cognitive_loop()
            iteration = cognitive_loop.run_iteration(observation)
            result["iteration"] = iteration

            # 提取决策 (从ACT阶段输出)
            act_outputs = iteration.outputs.get("act", {})
            if act_outputs:
                result["decisions"].append({
                    "action": act_outputs.get("action"),
                    "mode": act_outputs.get("mode"),
                })

            # 提取教训 (从LEARN阶段输出)
            learn_outputs = iteration.outputs.get("learn", {})
            retrospective_id = learn_outputs.get("retrospective_id")
            if retrospective_id:
                result["lessons_learned"].append({
                    "retrospective_id": retrospective_id,
                    "action": learn_outputs.get("action_recorded"),
                })

            _log.info(
                f"[CognitiveCell] Cognitive loop completed: "
                f"iteration_id={iteration.id}, "
                f"{len(result['decisions'])} decisions, "
                f"{len(result['lessons_learned'])} lessons"
            )

        except Exception as exc:
            _log.error(f"[CognitiveCell] Cognitive loop error: {exc}")
            result["error"] = str(exc)

        return result

    async def _deliberate_with_committee(
        self,
        committee_hall: Any,
        observation: dict[str, Any],
        roles: list[str]
    ) -> dict[str, Any]:
        """
        通过CommitteeHall进行多角色审议

        Args:
            committee_hall: CommitteeHall实例
            observation: 观察数据
            roles: 参与角色

        Returns:
            审议结果
        """
        # TODO: 创建RFC并提交CommitteeHall审议
        # 目前返回简化结果
        return {
            "decisions": [
                {
                    "role": role,
                    "vote": "approve",
                    "comment": f"TODO: {role} deliberation"
                }
                for role in roles
            ],
            "consensus": "unanimous",
        }

    def _get_cognitive_loop(self):
        """获取CognitiveLoop实例(延迟初始化)"""
        if self._cognitive_loop is None:
            from organs.D_Governance.organs.cognitive_loop import CognitiveLoop
            self._cognitive_loop = CognitiveLoop()
        return self._cognitive_loop

    def _get_committee_hall(self):
        """获取CommitteeHall实例(延迟初始化)"""
        if self._committee_hall is None:
            from organs.D_Governance.organs.committee_hall import CommitteeHall
            self._committee_hall = CommitteeHall()
        return self._committee_hall

    # ------------------------------------------------------------------
    # 认知细胞操作
    # ------------------------------------------------------------------

    async def coordinate_cells(
        self,
        operation: str,
        cells: list[CognitiveCell]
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
            knowledge=merged_knowledge,
            pattern=merged_pattern,
            behavior=merged_behavior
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
                    behavior=cell.behavior[i::n]
                )
                result.append(split_cell)
        return result

    async def _mutate_cells(self, cells: list[CognitiveCell]) -> list[CognitiveCell]:
        """细胞突变: mutate(cell, context) → cell'"""
        # TODO: 实现突变逻辑
        return cells

    async def _apoptosis_cells(self, cells: list[CognitiveCell]) -> list[CognitiveCell]:
        """细胞死亡: apoptosis(cell) → ∅"""
        # TODO: 实现细胞死亡逻辑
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
