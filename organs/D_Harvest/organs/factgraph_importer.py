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
# Factgraph Importer ≡ Module
# 内涵 ≝ {Factgraph, Importer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FactgraphImporter)}
# 功能 ⊢ {Factgraph_Importer, Init_Factgraph, Validate_Importer}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
FactGraph知识导入器 - 将收割的知识导入FactGraph

这个模块负责将Harvest收割的知识导入到D-Memory的FactGraph中，
实现知识与图谱的集成，支持三元组存储和语义检索。

遵循原则：
- KISS: 简单的批量导入，不过度设计
- SRP: 只负责导入，不负责提取或验证
- DRY: 复用KnowledgeStore的查询接口
"""
import asyncio
import importlib
import json
import logging
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Protocol
from urllib.parse import urlparse

from ..storage.knowledge_store import KnowledgeStore

_log = logging.getLogger(__name__)


class FactGraphLike(Protocol):
    """Minimal protocol for the FactGraph features used by the importer."""

    def add_facts(
        self,
        facts: list[tuple[str, str, str, dict[str, Any]]],
        _remote_sync: bool = False,
    ) -> object: ...

    def add_fact(
        self,
        subject: str,
        predicate: str,
        obj: str,
        metadata: dict[str, Any] | None = None,
    ) -> object: ...

    def get_sync_status(self) -> object: ...

    def recursive_query(
        self,
        subject: str,
        max_depth: int = 2,
        direction: str = "forward",
    ) -> object: ...


def _load_fact_graph_class() -> type[FactGraphLike] | None:
    try:
        module = importlib.import_module("organs.D_Memory.organs.fact_graph")
    except ModuleNotFoundError as exc:
        _log.warning("FactGraph module unavailable: %s", exc)
        return None
    except ImportError as exc:
        _log.warning("Failed to import FactGraph module: %s", exc)
        return None

    try:
        return module.FactGraph
    except AttributeError as exc:
        _log.warning("FactGraph class unavailable: %s", exc)
        return None


@dataclass
class ImportResult:
    """知识导入结果"""

    success: bool
    imported_count: int = 0
    skipped_count: int = 0
    error_count: int = 0
    errors: list[str] = field(default_factory=list)
    imported_ids: list[int] = field(default_factory=list)


class FactGraphImporter:
    """
    FactGraph知识导入器

    职责：
    - 从KnowledgeStore读取收割的知识
    - 转换为FactGraph三元组格式
    - 批量导入到FactGraph
    - 标记同步状态

    遵循原则：
    - KISS: 简单的批量导入，不过度设计
    - SRP: 只负责导入，不负责提取或验证
    - DRY: 复用KnowledgeStore的查询接口
    """

    # FactGraph节点ID格式要求
    _NODE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

    def __init__(
        self,
        knowledge_store: KnowledgeStore,
        factgraph: FactGraphLike | None = None,
        batch_size: int = 100,
        enable_vector_sync: bool = False,
    ) -> None:
        """
        初始化导入器

        Args:
            knowledge_store: KnowledgeStore实例
            factgraph: FactGraph实例（可选，默认自动创建）
            batch_size: 批量导入大小
            enable_vector_sync: 是否启用向量嵌入同步
        """
        self.store = knowledge_store
        self.batch_size = batch_size
        self.enable_vector_sync = enable_vector_sync

        # 初始化FactGraph
        if factgraph:
            self.fg = factgraph
        else:
            fact_graph_class = _load_fact_graph_class()
            if fact_graph_class is None:
                _log.warning("FactGraph不可用，导入器将运行在降级模式")
                self.fg = None
            else:
                self.fg = fact_graph_class()

    async def import_unsynced_knowledge(
        self, min_quality: float = 0.6, limit: int = 1000
    ) -> ImportResult:
        """
        导入未同步的知识到FactGraph

        Args:
            min_quality: 最低质量分数
            limit: 导入数量限制

        Returns:
            ImportResult导入结果
        """
        result = ImportResult(success=True)

        if self.fg is None:
            result.errors.append("FactGraph不可用")
            result.success = False
            return result

        try:
            # 获取未同步的知识条目
            items = await self.store.list_knowledge(
                limit=limit, min_quality=min_quality, unsynced_to_factgraph=True
            )

            _log.info(f"Found {len(items)} unsynced knowledge items")

            if not items:
                _log.info("No unsynced knowledge items found")
                return result

            # 批量导入
            imported_ids = []
            for i in range(0, len(items), self.batch_size):
                batch = items[i : i + self.batch_size]
                batch_result = await self._import_batch(batch)
                result.imported_count += batch_result.imported_count
                result.skipped_count += batch_result.skipped_count
                result.error_count += batch_result.error_count
                result.errors.extend(batch_result.errors)
                imported_ids.extend(batch_result.imported_ids)

                _log.info(
                    f"Batch {i // self.batch_size + 1}: "
                    f"imported={batch_result.imported_count}, "
                    f"skipped={batch_result.skipped_count}, "
                    f"errors={batch_result.error_count}"
                )

            # 标记已同步
            if imported_ids:
                await self.store.mark_factgraph_synced(imported_ids)
                _log.info(f"Marked {len(imported_ids)} items as synced")

            result.imported_ids = imported_ids

            # 判断整体成功
            if result.error_count > 0:
                result.success = False
                _log.warning(f"Import completed with {result.error_count} errors")

        except (OSError, ValueError, RuntimeError) as e:
            result.success = False
            result.errors.append(f"Import failed: {e}")
            _log.error(f"Import failed: {e}", exc_info=True)

        return result

    async def _import_batch(self, items: list[dict[str, Any]]) -> ImportResult:
        """
        批量导入知识条目

        Args:
            items: 知识条目列表

        Returns:
            ImportResult批量导入结果
        """
        result = ImportResult(success=True)

        for item in items:
            try:
                # 转换为三元组格式
                triples = self._convert_to_triples(item)

                # 导入到FactGraph
                if await self._insert_triples(triples):
                    result.imported_count += 1
                    result.imported_ids.append(item["id"])
                else:
                    result.skipped_count += 1

            except (ValueError, KeyError, TypeError) as e:
                result.error_count += 1
                error_msg = f"Item {item.get('id')}: {e}"
                result.errors.append(error_msg)
                _log.warning(f"Failed to import item {item.get('id')}: {e}")

        return result

    def _convert_to_triples(
        self, item: dict[str, Any]
    ) -> list[tuple[str, str, str, dict[str, Any] | None]]:
        """
        将知识条目转换为FactGraph三元组

        三元组格式: (subject, predicate, object, metadata)

        Args:
            item: 知识条目字典

        Returns:
            三元组列表（包含元数据）
        """
        triples = []
        item_id = str(item["id"])
        uri = item["uri"]
        title = item["title"]
        body = item["body"]
        metadata_raw = item.get("metadata", "{}")

        # 解析元数据
        if isinstance(metadata_raw, str):
            try:
                metadata = json.loads(metadata_raw)
            except json.JSONDecodeError:
                metadata = {}
        else:
            metadata = metadata_raw or {}

        # 标准化节点ID
        subject = self._normalize_node_id(f"knowledge_{item_id}")

        # 基础三元组：类型
        triples.append(
            (subject, "rdf_type", "KnowledgeItem", {"created_at": datetime.now(UTC).isoformat()})
        )

        # 标题关系
        triples.append(
            (
                subject,
                "dct_title",
                str(title)[:500],  # 限制长度
                {"source": "harvest"},
            )
        )

        # URI关系
        triples.append((subject, "dct_source", str(uri)[:1000], {"source": "harvest"}))

        # 正文关系（截断到合理长度）
        body_preview = str(body)[:2000]
        triples.append(
            (
                subject,
                "dct_description",
                body_preview,
                {"source": "harvest", "truncated": len(str(body)) > 2000},
            )
        )

        # 质量分数
        quality = float(item.get("quality_score", 0.0))
        triples.append((subject, "bos_qualityScore", str(quality), {"source": "harvest"}))

        # 收割时间
        harvested_at = item.get("harvested_at", datetime.now(UTC).isoformat())
        triples.append((subject, "bos_harvestedAt", str(harvested_at), {"source": "harvest"}))

        # 可见性
        visibility = item.get("visibility", "private")
        triples.append((subject, "bos_visibility", str(visibility), {"source": "harvest"}))

        # 来源域（从URI解析）
        try:
            parsed = urlparse(uri)
            if parsed.netloc:
                domain = parsed.netloc
                source_node = self._normalize_node_id(f"source_{domain}")

                # 创建来源节点
                triples.append((source_node, "rdf_type", "KnowledgeSource", {"source": "harvest"}))

                # 关联知识到来源
                triples.append((subject, "dct_sourceRef", source_node, {"source": "harvest"}))
        except (ValueError, TypeError) as e:
            _log.debug(f"Failed to parse URI {uri}: {e}")

        # 元数据扩展（如果包含结构化数据）
        for key, value in metadata.items():
            if isinstance(value, (str, int, float, bool)):
                # 标准化谓词
                predicate = self._normalize_node_id(f"bos_meta_{key}")

                triples.append(
                    (subject, predicate, str(value)[:500], {"source": "harvest", "meta_key": key})
                )

        return triples

    async def _insert_triples(
        self, triples: list[tuple[str, str, str, dict[str, Any] | None]]
    ) -> bool:
        """
        插入三元组到FactGraph

        Args:
            triples: 三元组列表 (subject, predicate, object, metadata)

        Returns:
            是否成功插入
        """
        if self.fg is None:
            _log.warning("FactGraph不可用，跳过插入")
            return False

        try:
            # 在线程池中执行同步的FactGraph操作
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._sync_insert_triples, triples)
            return True

        except (OSError, RuntimeError, AttributeError) as e:
            _log.error(f"Failed to insert triples: {e}", exc_info=True)
            return False

    def _sync_insert_triples(
        self, triples: list[tuple[str, str, str, dict[str, Any] | None]]
    ) -> None:
        """
        同步插入三元组（在线程池中执行）

        Args:
            triples: 三元组列表
        """
        # 使用FactGraph的add_fact方法批量插入
        fact_list = []
        for subj, pred, obj, metadata in triples:
            # add_fact签名: add_fact(sub, pred, obj, metadata=None)
            fact_list.append((subj, pred, obj, metadata or {}))

        # 批量插入
        if fact_list:
            try:
                # 调用add_facts批量插入
                self.fg.add_facts(fact_list, _remote_sync=False)
                _log.debug(f"Inserted {len(fact_list)} triples to FactGraph")
            except AttributeError:
                # 如果add_facts不存在，逐个插入
                for subj, pred, obj, metadata in fact_list:
                    try:
                        self.fg.add_fact(subj, pred, obj, metadata)
                    except (ValueError, TypeError, RuntimeError) as e:
                        _log.warning(f"Failed to insert triple ({subj}, {pred}, {obj}): {e}")

    def _normalize_node_id(self, node_id: str) -> str:
        """
        标准化节点ID以符合FactGraph要求

        FactGraph要求: ^[A-Za-z0-9][A-Za-z0-9._-]*$

        转换规则：
        - 冒号(:) 替换为下划线(_)
        - 连字符(-) 替换为下划线(_)
        - 确保以字母数字开头

        Args:
            node_id: 原始节点ID

        Returns:
            标准化后的节点ID
        """
        # 替换不合法字符
        normalized = node_id.replace(":", "_").replace("-", "_")

        # 如果不以字母数字开头，添加前缀
        if normalized and not normalized[0].isalnum():
            normalized = f"n_{normalized}"

        # 如果为空或全部不合法，返回默认值
        if not normalized or not self._NODE_ID_PATTERN.match(normalized):
            import hashlib

            # FIX: Use SHA-256 instead of MD5 for better security
            hash_suffix = hashlib.sha256(node_id.encode()).hexdigest()[:12]
            normalized = f"node_{hash_suffix}"

        return normalized

    async def get_import_stats(self) -> dict[str, Any]:
        """
        获取导入统计信息

        Returns:
            统计信息字典
        """
        store_stats = await self.store.get_stats()

        stats = {
            "knowledge_store": {
                "total_items": store_stats.get("total_items", 0),
                "factgraph_synced": store_stats.get("factgraph", {}).get("synced", 0),
                "factgraph_unsynced": store_stats.get("factgraph", {}).get("unsynced", 0),
                "average_quality": store_stats.get("average_quality_score", 0.0),
            },
            "factgraph_available": self.fg is not None,
            "batch_size": self.batch_size,
            "vector_sync_enabled": self.enable_vector_sync,
        }

        # 如果FactGraph可用，获取其统计信息
        if self.fg is not None:
            try:
                loop = asyncio.get_event_loop()
                fg_stats = await loop.run_in_executor(None, lambda: self.fg.get_sync_status())
                stats["factgraph"] = fg_stats
            except (OSError, RuntimeError, AttributeError) as e:
                _log.warning(f"Failed to get FactGraph stats: {e}")

        return stats

    async def sync_specific_items(self, item_ids: list[int]) -> ImportResult:
        """
        同步指定的知识条目到FactGraph

        Args:
            item_ids: 知识条目ID列表

        Returns:
            ImportResult同步结果
        """
        result = ImportResult(success=True)

        if self.fg is None:
            result.errors.append("FactGraph不可用")
            result.success = False
            return result

        try:
            # 获取指定条目
            items = []
            for item_id in item_ids:
                item = await self.store.get_knowledge(item_id)
                if item:
                    items.append(item)

            # 批量导入
            batch_result = await self._import_batch(items)
            result.imported_count = batch_result.imported_count
            result.skipped_count = batch_result.skipped_count
            result.error_count = batch_result.error_count
            result.errors = batch_result.errors
            result.imported_ids = batch_result.imported_ids

            # 标记已同步
            if result.imported_ids:
                await self.store.mark_factgraph_synced(result.imported_ids)

            _log.info(
                f"Synced {result.imported_count} items, "
                f"skipped {result.skipped_count}, "
                f"errors {result.error_count}"
            )

        except (OSError, ValueError, RuntimeError) as e:
            result.success = False
            result.errors.append(f"Sync failed: {e}")
            _log.error(f"Sync failed: {e}", exc_info=True)

        return result

    async def query_imported_knowledge(
        self, subject: str | None = None, limit: int = 100
    ) -> list[dict[str, Any]]:
        """
        查询已导入的知识

        Args:
            subject: 主题过滤（可选）
            limit: 返回数量限制

        Returns:
            知识三元组列表
        """
        if self.fg is None:
            return []

        try:
            loop = asyncio.get_event_loop()

            if subject:
                # 查询特定主体的所有三元组
                normalized_subject = self._normalize_node_id(subject)
                results = await loop.run_in_executor(
                    None,
                    lambda: self.fg.recursive_query(
                        normalized_subject, max_depth=2, direction="forward"
                    ),
                )
                return results[:limit]
            else:
                # 返回所有KnowledgeItem类型的节点
                # 这个查询比较复杂，简化处理
                return []

        except (OSError, RuntimeError, AttributeError) as e:
            _log.error(f"Failed to query imported knowledge: {e}")
            return []
