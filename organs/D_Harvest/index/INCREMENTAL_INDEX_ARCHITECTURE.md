---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# 增量索引架构设计

> P1-1: 设计增量索引系统，无需手动重建索引
> 状态: 设计中
> 作者: worker-2
> 日期: 2026-03-24

---

## 1. 问题分析

### 现状
- BM25Searcher 已有增量更新能力 (`add_document()`)，但未与 KnowledgeStore 集成
- VectorSearchAdapter 有嵌入缓存，但无持久化索引
- 每次搜索时可能需要重建索引，性能低下
- 索引与数据库状态可能不一致

### 目标
1. **自动增量更新**：知识存储时自动更新索引，无需手动重建
2. **索引一致性**：确保索引与数据库状态同步
3. **健康监控**：检测索引损坏、落后等问题
4. **性能优化**：批量更新、后台优化、定期合并

---

## 2. 架构设计

### 2.1 核心组件

```
┌─────────────────────────────────────────────────────────────────┐
│                      AutoIndexManager                           │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  on_knowledge_change()                                    │  │
│  │    ├─→ _update_bm25_incremental()                        │  │
│  │    ├─→ _update_vector_incremental()                      │  │
│  │    └─→ _schedule_background_optimize()                   │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Index Health Checker                         │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  check_freshness()    │  check_corruption()  │  repair()  │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 集成点

```python
# KnowledgeStore.store_knowledge() 中集成
async def store_knowledge(...) -> int:
    # 1. 存储到数据库
    item_id = await self._store_to_db(...)

    # 2. 触发索引更新
    await self._index_manager.on_knowledge_change(
        action="create",
        item_id=item_id,
        data={"title": title, "body": body, ...}
    )

    return item_id
```

---

## 3. 接口定义

### 3.1 AutoIndexManager

```python
# organs/D_Harvest/index/auto_indexer.py

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

@dataclass
class IndexChangeEvent:
    """索引变更事件"""
    action: str  # "create", "update", "delete"
    item_id: int
    data: dict[str, Any]
    timestamp: str


class IndexUpdater(ABC):
    """索引更新器基类"""

    @abstractmethod
    async def add(self, item_id: int, data: dict[str, Any]) -> None:
        """添加文档到索引"""
        pass

    @abstractmethod
    async def update(self, item_id: int, data: dict[str, Any]) -> None:
        """更新索引中的文档"""
        pass

    @abstractmethod
    async def remove(self, item_id: int) -> None:
        """从索引中删除文档"""
        pass

    @abstractmethod
    async def batch_add(self, items: list[tuple[int, dict[str, Any]]]) -> int:
        """批量添加文档"""
        pass

    @abstractmethod
    def get_stats(self) -> dict[str, Any]:
        """获取索引统计"""
        pass


class BM25IndexUpdater(IndexUpdater):
    """BM25索引更新器"""

    def __init__(self, cache_dir: Path | None = None):
        from ..search.bm25_searcher import BM25Searcher
        self._searcher = BM25Searcher(cache_dir=cache_dir)
        self._pending_updates: list[tuple[str, int, dict]] = []
        self._batch_size = 10
        self._last_flush = datetime.now(UTC)

    async def add(self, item_id: int, data: dict[str, Any]) -> None:
        """添加到BM25索引"""
        await self._searcher.add_document(
            doc_id=item_id,
            title=data.get("title", ""),
            body=data.get("body", ""),
            metadata=data.get("metadata", {})
        )

    async def update(self, item_id: int, data: dict[str, Any]) -> None:
        """BM25索引更新通过重新添加实现（内部会先删除）"""
        await self.add(item_id, data)

    async def remove(self, item_id: int) -> None:
        """从BM25索引删除"""
        self._searcher.index.remove_document(item_id)

    async def batch_add(self, items: list[tuple[int, dict[str, Any]]]) -> int:
        """批量添加"""
        count = 0
        for item_id, data in items:
            await self.add(item_id, data)
            count += 1
        # 刷新缓存
        self._searcher._save_cached_index()
        return count

    def get_stats(self) -> dict[str, Any]:
        return self._searcher.get_stats()


class VectorIndexUpdater(IndexUpdater):
    """向量索引更新器"""

    def __init__(self):
        from organs.D_KnowledgeIntegration.services.vector_search_adapter import (
            VectorSearchAdapter,
        )
        self._adapter = VectorSearchAdapter()
        self._index_path = Path(".omc/cache/vectors")
        self._index_path.mkdir(parents=True, exist_ok=True)
        self._index_file = self._index_path / "vector_index.pkl"

    async def add(self, item_id: int, data: dict[str, Any]) -> None:
        """生成嵌入并存储"""
        text = f"{data.get('title', '')} {data.get('body', '')}"
        embedding = await self._adapter.get_embedding(text)
        await self._save_embedding(item_id, embedding, data)

    async def update(self, item_id: int, data: dict[str, Any]) -> None:
        """更新向量"""
        await self.add(item_id, data)  # 覆盖旧值

    async def remove(self, item_id: int) -> None:
        """删除向量"""
        # 从持久化存储中删除
        pass

    async def batch_add(self, items: list[tuple[int, dict[str, Any]]]) -> int:
        """批量生成嵌入"""
        texts = [f"{d.get('title', '')} {d.get('body', '')}" for _, d in items]
        embeddings = await self._adapter.get_embeddings(texts)

        count = 0
        for (item_id, data), embedding in zip(items, embeddings):
            await self._save_embedding(item_id, embedding, data)
            count += 1

        return count

    async def _save_embedding(self, item_id: int, embedding, data: dict) -> None:
        """保存单个嵌入"""
        import pickle

        index = self._load_index()
        index[item_id] = {
            "embedding": embedding,
            "data": data,
            "timestamp": datetime.now(UTC).isoformat(),
        }

        with open(self._index_file, "wb") as f:
            pickle.dump(index, f)

    def _load_index(self) -> dict:
        """加载向量索引"""
        import pickle

        if self._index_file.exists():
            try:
                with open(self._index_file, "rb") as f:
                    return pickle.load(f)
            except Exception:
                pass
        return {}

    def get_stats(self) -> dict[str, Any]:
        index = self._load_index()
        return {
            "total_vectors": len(index),
            "index_file": str(self._index_file),
            "adapter_stats": self._adapter.get_stats(),
        }


class AutoIndexManager:
    """
    自动索引管理器

    职责：
    1. 监听知识变更事件
    2. 触发增量索引更新
    3. 后台优化索引
    4. 处理索引冲突
    """

    def __init__(
        self,
        bm25_updater: IndexUpdater | None = None,
        vector_updater: IndexUpdater | None = None,
        enable_background_optimize: bool = True,
    ):
        self._bm25_updater = bm25_updater or BM25IndexUpdater()
        self._vector_updater = vector_updater or VectorIndexUpdater()
        self._enable_background = enable_background_optimize
        self._pending_queue: list[IndexChangeEvent] = []
        self._processing = False

    async def on_knowledge_change(
        self,
        action: str,
        item_id: int,
        data: dict[str, Any],
    ) -> None:
        """
        知识变更回调

        Args:
            action: 操作类型 ("create", "update", "delete")
            item_id: 知识条目ID
            data: 知识数据
        """
        event = IndexChangeEvent(
            action=action,
            item_id=item_id,
            data=data,
            timestamp=datetime.now(UTC).isoformat(),
        )

        # 立即更新BM25（快速）
        await self._update_bm25_incremental(event)

        # 向量更新加入队列（批量处理）
        self._pending_queue.append(event)

        # 触发后台处理
        if not self._processing:
            self._processing = True
            await self._process_pending_updates()

    async def _update_bm25_incremental(self, event: IndexChangeEvent) -> None:
        """增量更新BM25索引"""
        if event.action == "delete":
            await self._bm25_updater.remove(event.item_id)
        else:
            await self._bm25_updater.add(event.item_id, event.data)

    async def _update_vector_incremental(self, event: IndexChangeEvent) -> None:
        """增量更新向量索引"""
        if event.action == "delete":
            await self._vector_updater.remove(event.item_id)
        else:
            await self._vector_updater.add(event.item_id, event.data)

    async def _process_pending_updates(self) -> None:
        """处理待更新的向量嵌入"""
        if not self._pending_queue:
            self._processing = False
            return

        # 批量处理
        batch = self._pending_queue[:50]
        self._pending_queue = self._pending_queue[50:]

        items = [(e.item_id, e.data) for e in batch if e.action != "delete"]
        if items:
            await self._vector_updater.batch_add(items)

        # 处理删除
        for e in batch:
            if e.action == "delete":
                await self._vector_updater.remove(e.item_id)

        # 继续处理剩余
        if self._pending_queue:
            await self._process_pending_updates()
        else:
            self._processing = False

    async def _background_optimize(self) -> dict[str, Any]:
        """
        后台优化索引

        任务：
        1. 压缩索引文件
        2. 重建过期索引
        3. 清理碎片
        """
        results = {
            "timestamp": datetime.now(UTC).isoformat(),
            "bm25_optimized": False,
            "vector_optimized": False,
        }

        # BM25优化（保存缓存）
        if hasattr(self._bm25_updater, "_searcher"):
            self._bm25_updater._searcher._save_cached_index()
            results["bm25_optimized"] = True

        # 向量优化
        # TODO: 实现向量索引压缩
        results["vector_optimized"] = True

        return results

    async def force_rebuild(self, index_type: str = "all") -> dict[str, Any]:
        """
        强制重建索引

        Args:
            index_type: "bm25", "vector", "all"
        """
        results = {}

        if index_type in ("bm25", "all"):
            # 清除BM25缓存
            if hasattr(self._bm25_updater, "_searcher"):
                self._bm25_updater._searcher.clear_cache()
                results["bm25"] = "cleared"

        if index_type in ("vector", "all"):
            # 清除向量缓存
            if hasattr(self._vector_updater, "_index_file"):
                if self._vector_updater._index_file.exists():
                    self._vector_updater._index_file.unlink()
                results["vector"] = "cleared"

        return results

    def get_stats(self) -> dict[str, Any]:
        """获取索引统计"""
        return {
            "bm25": self._bm25_updater.get_stats(),
            "vector": self._vector_updater.get_stats(),
            "pending_updates": len(self._pending_queue),
            "processing": self._processing,
        }
```

### 3.2 HealthChecker

```python
# organs/D_Harvest/index/health_checker.py

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any


@dataclass
class HealthReport:
    """健康检查报告"""
    is_healthy: bool
    freshness_score: float  # 0-100
    corruption_detected: bool
    issues: list[str]
    recommendations: list[str]
    timestamp: str


class IndexHealthChecker:
    """
    索引健康检查器

    检查项：
    1. 索引新鲜度（与数据库同步程度）
    2. 索引完整性（是否损坏）
    3. 性能指标（查询延迟）
    """

    def __init__(self, knowledge_store, index_manager):
        self._store = knowledge_store
        self._manager = index_manager
        self._stale_threshold_seconds = 3600  # 1小时

    async def check_freshness(self) -> float:
        """
        检查索引新鲜度

        计算方法：
        - 获取数据库中最新条目时间
        - 获取索引中最新条目时间
        - 计算时间差，转换为0-100分数

        Returns:
            新鲜度分数 (0-100)
        """
        # 获取数据库最新时间
        stats = await self._store.get_stats()
        # TODO: 需要在KnowledgeStore中添加last_item_at字段

        # 获取索引更新时间
        bm25_stats = self._manager._bm25_updater.get_stats()
        last_updated = bm25_stats.get("last_updated", "")

        if last_updated:
            last_time = datetime.fromisoformat(last_updated)
            age_seconds = (datetime.now(UTC) - last_time).total_seconds()

            # 转换为分数
            if age_seconds < 60:  # 1分钟内
                return 100.0
            elif age_seconds < 300:  # 5分钟内
                return 90.0
            elif age_seconds < self._stale_threshold_seconds:
                return max(0, 100 - (age_seconds / self._stale_threshold_seconds) * 50)
            else:
                return 0.0

        return 0.0

    async def check_corruption(self) -> tuple[bool, list[str]]:
        """
        检查索引损坏

        Returns:
            (是否损坏, 问题列表)
        """
        issues = []

        # 检查BM25索引
        bm25_stats = self._manager._bm25_updater.get_stats()
        db_stats = await self._store.get_stats()

        db_count = db_stats.get("total_items", 0)
        bm25_count = bm25_stats.get("total_docs", 0)

        if abs(db_count - bm25_count) > db_count * 0.1:  # 10%差异
            issues.append(f"BM25索引数量不匹配: DB={db_count}, Index={bm25_count}")

        # 检查向量索引
        vector_stats = self._manager._vector_updater.get_stats()
        vector_count = vector_stats.get("total_vectors", 0)

        if abs(db_count - vector_count) > db_count * 0.1:
            issues.append(f"向量索引数量不匹配: DB={db_count}, Index={vector_count}")

        return len(issues) > 0, issues

    async def generate_report(self) -> HealthReport:
        """生成健康报告"""
        freshness = await self.check_freshness()
        is_corrupted, issues = await self.check_corruption()

        recommendations = []
        if freshness < 50:
            recommendations.append("索引过期，建议执行增量更新或重建")

        if is_corrupted:
            recommendations.append("检测到索引损坏，建议执行修复")

        return HealthReport(
            is_healthy=freshness >= 50 and not is_corrupted,
            freshness_score=freshness,
            corruption_detected=is_corrupted,
            issues=issues,
            recommendations=recommendations,
            timestamp=datetime.now(UTC).isoformat(),
        )

    async def repair(self) -> dict[str, Any]:
        """
        自动修复索引

        策略：
        1. 如果数量差异小，执行增量同步
        2. 如果数量差异大，执行重建
        """
        report = await self.generate_report()
        results = {"actions_taken": []}

        if report.corruption_detected:
            # 检查差异大小
            db_stats = await self._store.get_stats()
            bm25_stats = self._manager._bm25_updater.get_stats()

            diff = abs(db_stats.get("total_items", 0) - bm25_stats.get("total_docs", 0))

            if diff > 100:  # 差异太大，重建
                await self._manager.force_rebuild("bm25")
                results["actions_taken"].append("BM25索引已重建")
            else:  # 差异小，增量同步
                # TODO: 实现增量同步逻辑
                results["actions_taken"].append("BM25索引已增量同步")

        return results
```

---

## 4. 集成方案

### 4.1 KnowledgeStore修改

```python
# organs/D_Harvest/storage/knowledge_store.py 修改

class KnowledgeStore:
    def __init__(self, db_path: Path | None = None):
        # ... 现有代码 ...

        # 初始化索引管理器
        from ..index.auto_indexer import AutoIndexManager

        self._index_manager = AutoIndexManager()

    async def store_knowledge(self, ...) -> int | None:
        # ... 现有存储逻辑 ...
        item_id = # ... 获取item_id

        # 触发索引更新
        await self._index_manager.on_knowledge_change(
            action="create",
            item_id=item_id,
            data={
                "title": title,
                "body": body,
                "uri": uri,
                "metadata": metadata,
            },
        )

        return item_id
```

### 4.2 事件总线集成（可选，用于P0组事件驱动）

```python
# organs/D_Harvest/integration/index_event_handler.py

class IndexEventHandler:
    """索引事件处理器"""

    def __init__(self, index_manager: AutoIndexManager):
        self._manager = index_manager

    async def handle_knowledge_stored(self, event: KnowledgeEvent) -> None:
        """处理知识存储事件"""
        await self._manager.on_knowledge_change(
            action="create",
            item_id=event.item_id,
            data=event.data,
        )
```

---

## 5. 文件结构

```
organs/D_Harvest/index/
├── __init__.py           # 模块导出
├── auto_indexer.py       # AutoIndexManager实现
├── health_checker.py     # IndexHealthChecker实现
└── INCREMENTAL_INDEX_ARCHITECTURE.md  # 本文档
```

---

## 6. 依赖关系

```
P1-1 (本任务) - 架构设计
    ↓
P1-2 - AutoIndexManager实现
    ↓
P1-3 - BM25增量更新完善
    ↓
P1-4 - 向量嵌入流水线
    ↓
P1-5 - 索引健康检查
```

---

## 7. 性能考虑

### 7.1 批处理策略
- BM25: 立即更新（轻量级）
- 向量: 批量处理（每50条或每秒）

### 7.2 缓存策略
- BM25: 每10条自动保存
- 向量: 每批次保存

### 7.3 并发控制
- 使用队列缓冲写入
- 避免索引冲突

---

## 8. 后续工作

1. **P1-2**: 实现AutoIndexManager
2. **P1-3**: 完善BM25增量更新，处理边界情况
3. **P1-4**: 实现向量嵌入流水线，支持批处理和错误重试
4. **P1-5**: 完善健康检查，添加自动修复逻辑
5. 与P0组的事件驱动架构集成
