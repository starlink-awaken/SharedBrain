# ---
# domain: D-Harvest
# layer: organ
# status: active
# -*-
"""
下游处理触发器
在 Markdown 文件写入后触发 D_KnowledgeIntegration 处理
"""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path

_log = logging.getLogger(__name__)


async def trigger_downstream_processing(md_file_path: Path) -> None:
    """
    触发下游处理流程

    当新的Markdown文件写入knowledge/目录后，自动触发：
    1. D_KnowledgeIntegration重新收割知识文件(更新索引)
    2. 通知系统知识库已更新

    Args:
        md_file_path: 新写入的 Markdown 文件路径
    """
    _log.info(f"Triggering downstream processing for: {md_file_path}")

    try:
        # 异步触发，不阻塞主流程
        await _process_downstream_async(md_file_path)
    except Exception as exc:
        _log.warning(f"Downstream processing failed for {md_file_path}: {exc}")


async def _process_downstream_async(md_file_path: Path) -> None:
    """
    异步执行下游处理

    Args:
        md_file_path: 新写入的 Markdown 文件路径
    """
    # 注意：这里预留集成点
    # 实际的下游处理需要根据D_KnowledgeIntegration的具体API实现

    _log.info(f"Processing downstream for: {md_file_path}")

    # TODO: 集成KnowledgeHarvester更新索引
    # try:
    #     from organs.D_KnowledgeIntegration.organs.knowledge_harvester import (
    #         KnowledgeHarvester,
    #     )
    #
    #     harvester = KnowledgeHarvester(Path("knowledge/"))
    #     articles = harvester.harvest()
    #     _log.info(f"Updated index with {len(articles)} articles")
    # except ImportError:
    #     _log.warning("KnowledgeHarvester not available, skipping index update")

    # TODO: 触发FactGraph增量导入
    # try:
    #     from organs.D_KnowledgeIntegration.organs.harvest_integration_bridge import (
    #         HarvestIntegrationBridge,
    #     )
    #
    #     # 触发FactGraph更新
    #     _log.info("Triggering FactGraph update")
    # except ImportError:
    #     _log.warning("HarvestIntegrationBridge not available, skipping FactGraph update")

    _log.info(f"Downstream processing completed for: {md_file_path}")


class DownstreamTrigger:
    """
    下游处理触发器类
    提供更灵活的触发配置和管理
    """

    def __init__(
        self,
        enable_index_update: bool = True,
        enable_factgraph_update: bool = True,
        processing_delay_seconds: float = 1.0,
    ) -> None:
        """
        初始化下游触发器

        Args:
            enable_index_update: 是否启用索引更新
            enable_factgraph_update: 是否启用FactGraph更新
            processing_delay_seconds: 处理延迟(秒)，避免频繁触发
        """
        self.enable_index_update = enable_index_update
        self.enable_factgraph_update = enable_factgraph_update
        self.processing_delay = processing_delay_seconds
        self._last_processed: dict[str, float] = {}
        self._lock = asyncio.Lock()

    async def trigger(self, md_file_path: Path) -> None:
        """
        触发下游处理(带防抖)

        Args:
            md_file_path: 新写入的Markdown文件路径
        """
        file_key = str(md_file_path)

        async with self._lock:
            # 检查是否需要延迟处理
            import time

            now = time.time()
            last_time = self._last_processed.get(file_key, 0)

            if now - last_time < self.processing_delay:
                _log.debug(f"Skipping downstream trigger (too soon): {md_file_path}")
                return

            self._last_processed[file_key] = now

        # 延迟执行，避免阻塞
        await trigger_downstream_processing(md_file_path)


def get_downstream_trigger(
    enable_index_update: bool = True,
    enable_factgraph_update: bool = True,
    processing_delay_seconds: float = 1.0,
) -> DownstreamTrigger:
    """
    工厂函数：获取下游触发器实例

    Args:
        enable_index_update: 是否启用索引更新
        enable_factgraph_update: 是否启用FactGraph更新
        processing_delay_seconds: 处理延迟

    Returns:
        DownstreamTrigger实例
    """
    return DownstreamTrigger(
        enable_index_update=enable_index_update,
        enable_factgraph_update=enable_factgraph_update,
        processing_delay_seconds=processing_delay_seconds,
    )
