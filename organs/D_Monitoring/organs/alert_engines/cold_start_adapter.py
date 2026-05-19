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
# Cold Start Adapter ≡ Module
# 内涵 ≝ {Cold, Start, Adapter}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ColdStartAdapter)}
# 功能 ⊢ {Cold_Start, Start_Adapter, Adapter_Init}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: "2026-04-02"
Summary: Cold start adapter for anomaly detection - enables fast startup
---

Cold Start Adapter - 冷启动适配器

解决AnomalyDetector需要min_samples=30才能工作的问题，
通过迁移学习和渐进式基线切换实现快速启动。
"""


import asyncio
import json
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


@dataclass
class BaselineSnapshot:
    """基线快照"""
    endpoint: str
    metric_name: str
    baseline_value: float
    std_dev: float
    sample_count: int
    source_node: str
    timestamp: datetime


class ColdStartAdapter(BaseMembrane):
    """冷启动适配器

    实现基于迁移学习的快速启动：
    1. 从联邦其他节点获取基线数据
    2. 使用迁移基线作为初始值
    3. 渐进式切换到本地基线

    Example:
        >>> adapter = ColdStartAdapter(node_id="node-1", peers=["node-2", "node-3"])
        >>> baseline = await adapter.get_baseline("endpoint-1", "latency")
        >>> # 如果本地数据不足，会自动从peers获取
    """

    # 配置
    MIN_LOCAL_SAMPLES = 5  # 降低本地样本要求
    MIN_PEER_SAMPLES = 20  # 来自peers的最小样本数
    TRANSITION_PERIOD_MINUTES = 10  # 渐进切换周期

    def __init__(
        self,
        node_id: str,
        peers: list[str],
        data_dir: str = "data/monitoring/cold_start",
        peer_query_timeout: float = 5.0
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/alert_engines/cold_start_adapter.py")
        self.node_id = node_id
        self.peers = peers
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.peer_query_timeout = peer_query_timeout

        # 本地基线缓存
        self._local_baselines: dict[str, dict[str, Any]] = {}
        self._local_baseline_file = self.data_dir / f"baselines_{node_id}.json"
        self._load_local_baselines()

        # 迁移基线缓存
        self._migrated_baselines: dict[str, BaselineSnapshot] = {}
        self._migration_time: dict[str, datetime] = {}

        # 混合权重 (0 = 全部迁移, 1 = 全部本地)
        self._transition_weights: dict[str, float] = {}

    def _load_local_baselines(self) -> None:
        """加载本地基线"""
        if self._local_baseline_file.exists():
            try:
                with open(self._local_baseline_file) as f:
                    self._local_baselines = json.load(f)
            except (OSError, json.JSONDecodeError, ValueError) as e:
                logger.error(f"Failed to load local baselines: {e}")
                self._local_baselines = {}

    def _save_local_baselines(self) -> None:
        """保存本地基线"""
        try:
            with open(self._local_baseline_file, 'w') as f:
                json.dump(self._local_baselines, f, indent=2)
        except (OSError, TypeError) as e:
            logger.error(f"Failed to save local baselines: {e}")

    async def get_baseline(
        self,
        endpoint: str,
        metric_name: str,
        local_stats: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        """获取基线值

        优先使用本地基线，如果样本不足则从peers迁移。

        Args:
            endpoint: 监控端点
            metric_name: 指标名称
            local_stats: 本地统计信息 (count, mean, std)

        Returns:
            基线信息，包含基线值和标准差
        """
        key = f"{endpoint}:{metric_name}"

        # 检查本地样本是否足够
        local_count = local_stats.get("count", 0) if local_stats else 0

        if local_count >= self.MIN_LOCAL_SAMPLES:
            # 本地样本足够，使用本地基线
            if key not in self._transition_weights:
                self._transition_weights[key] = 1.0
            else:
                # 渐进增加本地权重
                self._transition_weights[key] = min(
                    1.0,
                    self._transition_weights[key] + 0.1
                )

            # 如果正在迁移，计算混合基线
            if key in self._migrated_baselines and self._transition_weights[key] < 1.0:
                return await self._compute_blended_baseline(
                    key, local_stats, self._migrated_baselines[key]
                )

            # 使用纯本地基线
            return {
                "baseline_value": local_stats["mean"],
                "std_dev": local_stats["std"],
                "source": "local",
                "sample_count": local_count,
                "confidence": min(1.0, local_count / 30)
            }

        # 本地样本不足，尝试迁移
        if key not in self._migrated_baselines:
            logger.info(f"[ColdStart] Local samples insufficient ({local_count}), querying peers...")
            migrated = await self._query_peer_baselines(endpoint, metric_name)
            if migrated:
                self._migrated_baselines[key] = migrated
                self._migration_time[key] = datetime.now(UTC)
                self._transition_weights[key] = 0.0

        # 使用迁移基线
        if key in self._migrated_baselines:
            baseline = self._migrated_baselines[key]
            return {
                "baseline_value": baseline.baseline_value,
                "std_dev": baseline.std_dev,
                "source": f"migrated_from_{baseline.source_node}",
                "sample_count": baseline.sample_count,
                "confidence": 0.6,  # 迁移基线置信度较低
                "transition_weight": self._transition_weights.get(key, 0.0)
            }

        # 没有任何基线可用
        logger.warning(f"[ColdStart] No baseline available for {key}")
        return None

    async def _query_peer_baselines(
        self,
        endpoint: str,
        metric_name: str
    ) -> BaselineSnapshot | None:
        """从peers查询基线"""
        queries = []
        for peer in self.peers:
            queries.append(self._query_single_peer(peer, endpoint, metric_name))

        # 并发查询所有peers
        results = await asyncio.gather(*queries, return_exceptions=True)

        # 收集成功的结果
        valid_baselines = []
        for result in results:
            if isinstance(result, BaselineSnapshot):
                valid_baselines.append(result)

        if not valid_baselines:
            return None

        # 选择样本数最多的基线
        best = max(valid_baselines, key=lambda b: b.sample_count)

        if best.sample_count < self.MIN_PEER_SAMPLES:
            logger.warning(f"[ColdStart] Best peer baseline has only {best.sample_count} samples")

        logger.info(f"[ColdStart] Migrated baseline from {best.source_node} "
                   f"({best.sample_count} samples)")
        return best

    async def _query_single_peer(
        self,
        peer: str,
        endpoint: str,
        metric_name: str
    ) -> BaselineSnapshot | None:
        """查询单个peer的基线"""
        try:
            # 这里简化实现，实际应该发送HTTP/RPC请求
            # 模拟网络延迟
            await asyncio.sleep(0.01)

            # 模拟从peer获取数据
            # 实际实现应该调用peer的API
            return None  # 模拟未获取到

        except TimeoutError:
            logger.debug(f"[ColdStart] Timeout querying peer {peer}")
            return None
        except (OSError, ConnectionError, RuntimeError) as e:
            logger.debug(f"[ColdStart] Error querying peer {peer}: {e}")
            return None

    async def _compute_blended_baseline(
        self,
        key: str,
        local_stats: dict[str, Any],
        migrated: BaselineSnapshot
    ) -> dict[str, Any]:
        """计算混合基线"""
        weight = self._transition_weights.get(key, 0.5)

        # 加权平均
        blended_value = (
            weight * local_stats["mean"] +
            (1 - weight) * migrated.baseline_value
        )

        # 标准差也做加权
        blended_std = (
            weight * local_stats["std"] +
            (1 - weight) * migrated.std_dev
        )

        return {
            "baseline_value": blended_value,
            "std_dev": blended_std,
            "source": "blended",
            "local_weight": weight,
            "migrated_weight": 1 - weight,
            "confidence": 0.6 + 0.4 * weight  # 随本地权重增加而增加
        }

    def update_local_baseline(
        self,
        endpoint: str,
        metric_name: str,
        baseline_value: float,
        std_dev: float,
        sample_count: int
    ) -> None:
        """更新本地基线"""
        key = f"{endpoint}:{metric_name}"

        self._local_baselines[key] = {
            "endpoint": endpoint,
            "metric_name": metric_name,
            "baseline_value": baseline_value,
            "std_dev": std_dev,
            "sample_count": sample_count,
            "updated_at": datetime.now(UTC).isoformat()
        }

        self._save_local_baselines()

    def get_status(self) -> dict[str, Any]:
        """获取适配器状态"""
        return {
            "local_baselines_count": len(self._local_baselines),
            "migrated_baselines_count": len(self._migrated_baselines),
            "peers": self.peers,
            "transition_weights": self._transition_weights
        }
