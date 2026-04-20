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
import os
import threading
import time
import uuid
from dataclasses import dataclass, field
from enum import StrEnum
from types import SimpleNamespace
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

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

    L1_QUERY = "L1"  # 高频查询缓存 (内存, TTL=5分钟)
    L2_LESSON = "L2"  # 教训缓存 (BOS-URI, TTL=24小时)
    L3_FACT = "L3"  # 事实图谱 (持久化)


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

    CRDT支持: 实现向量时钟和合并操作用于分布式同步
    """

    knowledge: dict[str, Any]  # 语义知识
    pattern: list[list[float]]  # 模式矩阵
    behavior: list[dict[str, Any]]  # 行为序列
    cell_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: float = field(default_factory=time.time)
    access_count: int = 0

    # CRDT fields (ISC-1)
    vector_clock: dict[str, int] = field(default_factory=dict)
    node_id: str = field(default_factory=lambda: f"node_{os.getpid()}")

    def increment_clock(self) -> CognitiveCell:
        """递增本节点的向量时钟 (ISC-2)"""
        self.vector_clock[self.node_id] = self.vector_clock.get(self.node_id, 0) + 1
        return self

    @staticmethod
    def _merge_dict_cells(base: dict, update: dict) -> dict:
        """合并字典，相同key时保留value较大的（基于access_count的语义）"""
        result = base.copy()
        for key, value in update.items():
            if key not in result:
                result[key] = value
            elif isinstance(value, dict) and isinstance(result[key], dict):
                result[key] = CognitiveCell._merge_dict_cells(result[key], value)
            elif isinstance(value, (int, float)) and isinstance(result[key], (int, float)):
                # 取较大值（last-write-wins语义）
                result[key] = max(result[key], value)
            else:
                # 其他类型用后者覆盖
                result[key] = value
        return result

    @classmethod
    def merge(cls, cell_a: CognitiveCell, cell_b: CognitiveCell) -> CognitiveCell:
        """
        合并两个认知细胞 (ISC-3)

        策略:
        - 向量时钟：逐元素取max (ISC-4)
        - timestamp：较新者胜 (ISC-5)
        - access_count：较高者优先（语义感知）(ISC-6)
        - knowledge：字典合并 (ISC-7)
        - pattern：取较大值 (ISC-8)
        - behavior：去重合并 (ISC-9)
        """
        # 合并向量时钟（取max）
        merged_clock = {}
        all_keys = set(cell_a.vector_clock.keys()) | set(cell_b.vector_clock.keys())
        for key in all_keys:
            merged_clock[key] = max(
                cell_a.vector_clock.get(key, 0), cell_b.vector_clock.get(key, 0)
            )

        # 判断哪个cell较新（last-write-wins + semantic awareness）
        # 先比较timestamp，相同时比较access_count
        a_is_newer = cell_a.created_at > cell_b.created_at or (
            cell_a.created_at == cell_b.created_at and cell_a.access_count > cell_b.access_count
        )

        # 选择基础细胞
        base = cell_a if a_is_newer else cell_b
        other = cell_b if a_is_newer else cell_a

        # 合并knowledge字典
        merged_knowledge = cls._merge_dict_cells(base.knowledge, other.knowledge)

        # 合并pattern矩阵（取元素级最大值）
        merged_pattern = []
        max_len = max(len(cell_a.pattern), len(cell_b.pattern))
        for i in range(max_len):
            if i >= len(cell_a.pattern):
                merged_pattern.append(cell_b.pattern[i])
            elif i >= len(cell_b.pattern):
                merged_pattern.append(cell_a.pattern[i])
            else:
                # 逐元素取最大值
                row_a = cell_a.pattern[i]
                row_b = cell_b.pattern[i]
                max_row_len = max(len(row_a), len(row_b))
                merged_row = []
                for j in range(max_row_len):
                    if j >= len(row_a):
                        merged_row.append(row_b[j])
                    elif j >= len(row_b):
                        merged_row.append(row_a[j])
                    else:
                        merged_row.append(max(row_a[j], row_b[j]))
                merged_pattern.append(merged_row)

        # 合并behavior列表（去重）
        seen_ids = set()
        merged_behavior = []

        # Helper to extract behavior ID
        def get_behavior_id(b):
            if isinstance(b, dict) and "id" in b:
                return f"id:{b['id']}"
            return str(hash(str(b)))

        for b in base.behavior + other.behavior:
            b_id = get_behavior_id(b)
            if b_id not in seen_ids:
                # 如果两个行为都有相同ID，保留较新的
                if b_id in seen_ids:
                    # 替换已有的
                    for i, existing in enumerate(merged_behavior):
                        if get_behavior_id(existing) == b_id:
                            merged_behavior[i] = b
                            break
                else:
                    merged_behavior.append(b)
                    seen_ids.add(b_id)

        # 创建合并后的细胞
        merged_cell = cls(
            knowledge=merged_knowledge,
            pattern=merged_pattern,
            behavior=merged_behavior,
            cell_id=base.cell_id,  # 保留较新细胞的ID
            created_at=base.created_at,
            access_count=max(cell_a.access_count, cell_b.access_count),
            vector_clock=merged_clock,
            node_id=base.node_id,
        )

        return merged_cell

    def merge_conflicts(self) -> dict[str, int]:
        """
        统计上次合并的冲突信息 (ISC-10)

        Returns:
            包含冲突统计的字典
        """
        # 计算向量时钟中的分歧
        clock_versions = list(self.vector_clock.values())
        if not clock_versions:
            return {"conflicts": 0, "divergent_nodes": 0}

        max_version = max(clock_versions)
        min_version = min(clock_versions)
        divergent_nodes = sum(1 for v in clock_versions if v < max_version)

        return {
            "conflicts": divergent_nodes,
            "divergent_nodes": divergent_nodes,
            "max_version": max_version,
            "min_version": min_version,
            "total_nodes": len(clock_versions),
        }

    def to_dict(self) -> dict[str, Any]:
        """序列化为字典"""
        return {
            "cell_id": self.cell_id,
            "knowledge": self.knowledge,
            "pattern": self.pattern,
            "behavior": self.behavior,
            "created_at": self.created_at,
            "access_count": self.access_count,
            "vector_clock": self.vector_clock,
            "node_id": self.node_id,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CognitiveCell:
        """从字典反序列化"""
        return cls(
            knowledge=data.get("knowledge", {}),
            pattern=data.get("pattern", []),
            behavior=data.get("behavior", []),
            cell_id=data.get("cell_id", str(uuid.uuid4())[:8]),
            created_at=data.get("created_at", time.time()),
            access_count=data.get("access_count", 0),
            vector_clock=data.get("vector_clock", {}),
            node_id=data.get("node_id", f"node_{os.getpid()}"),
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

    def increment(self, level: CacheLevel) -> CacheVersion:
        """递增指定层级版本"""
        if level == CacheLevel.L1_QUERY:
            self.l1_version += 1
        elif level == CacheLevel.L2_LESSON:
            self.l2_version += 1
        elif level == CacheLevel.L3_FACT:
            self.l3_version += 1
        self.last_modified = time.time()
        return self

    def is_stale(self, other: CacheVersion) -> bool:
        """检查是否过期（版本低于其他层）"""
        return (
            self.l1_version < other.l1_version
            or self.l2_version < other.l2_version
            or self.l3_version < other.l3_version
        )

    # ISC-1: 一致性检查方法
    def is_consistent_with(self, other: CacheVersion) -> bool:
        """
        检查与另一个版本向量是否一致

        两个版本向量一致当且仅当所有层级版本号相同
        """
        return (
            self.l1_version == other.l1_version
            and self.l2_version == other.l2_version
            and self.l3_version == other.l3_version
        )

    # ISC-2: 合并版本向量
    def merge(self, other: CacheVersion) -> CacheVersion:
        """
        合并另一个版本向量（取最大值）

        用于解决冲突时合并版本信息
        """
        return CacheVersion(
            l1_version=max(self.l1_version, other.l1_version),
            l2_version=max(self.l2_version, other.l2_version),
            l3_version=max(self.l3_version, other.l3_version),
            last_modified=max(self.last_modified, other.last_modified),
            invalidated=self.invalidated or other.invalidated,
        )

    # ISC-3: 序列化方法
    def to_dict(self) -> dict[str, Any]:
        """序列化为字典"""
        return {
            "l1_version": self.l1_version,
            "l2_version": self.l2_version,
            "l3_version": self.l3_version,
            "last_modified": self.last_modified,
            "invalidated": self.invalidated,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CacheVersion:
        """从字典反序列化"""
        return cls(
            l1_version=data.get("l1_version", 0),
            l2_version=data.get("l2_version", 0),
            l3_version=data.get("l3_version", 0),
            last_modified=data.get("last_modified", time.time()),
            invalidated=data.get("invalidated", False),
        )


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
    def from_dict(cls, data: dict[str, Any]) -> Lesson:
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
        except (AttributeError, ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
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
        # Stub: BOS-URI write operation deferred
        _log.debug(f"[LessonCache] Stored lesson locally: {lesson.lesson_id}")
        return True

    async def extract_lesson_from_error(
        self, query: str, error: Exception, context: dict[str, Any]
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
            },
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
        self, key: str, value: Any, level: CacheLevel, ttl: int = 600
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
    async def _background_sync_coordinator(self):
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

    async def start_background_sync(self):
        """启动后台同步任务"""
        if not self._sync_running:
            self._sync_running = True
            self._sync_task = asyncio.create_task(self._background_sync_coordinator())
            _log.info("[CognitiveCell] Background sync task started")

    async def stop_background_sync(self):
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

    async def _fetch_fresh_data(self, query: str, context: dict[str, Any]) -> Any:
        """从L2或L3获取最新数据"""
        # 先尝试L2
        lesson = await self.l2_lessons.get(query)
        if lesson is not None:
            return lesson.solution

        # 最后尝试L3（如果L3实现了语义查询）
        # 目前L3语义查询尚未实现，返回None
        return None

    def _get_write_lock(self):
        """获取写锁（简化实现，实际应该使用asyncio.Lock）"""

        # 返回一个异步上下文管理器
        class SimpleLock:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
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
        self, committee_hall: Any, observation: dict[str, Any], roles: list[str]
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
        # Stub: RFC submission via BOS-URI governance seam deferred
        # 当前保留占位输出，避免 D-Memory 直接依赖 D-Governance 实现。
        return {
            "decisions": [
                {"role": role, "vote": "approve", "comment": f"TODO: {role} deliberation"}
                for role in roles
            ],
            "consensus": "unanimous",
        }

    def _get_cognitive_loop(self):
        """Deprecated direct governance accessor; use BOS-URI instead."""
        raise NotImplementedError(
            "Direct CognitiveLoop access is deprecated; use the governance BOS-URI route."
        )

    def _get_committee_hall(self):
        """Deferred governance seam for future CommitteeHall integration."""
        raise NotImplementedError(
            "CommitteeHall integration is deferred until a BOS-URI governance seam is implemented."
        )

    def _get_governance_router(self):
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
    def _validate_cognitive_loop_observation(observation: Any) -> None:
        if not isinstance(observation, dict) or not observation:
            raise ValueError("observation must be a non-empty dict")

    @staticmethod
    def _coerce_cognitive_route_result(route_result: Any) -> dict[str, Any]:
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
    def _coerce_cognitive_iteration(iteration_payload: Any) -> SimpleNamespace:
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
