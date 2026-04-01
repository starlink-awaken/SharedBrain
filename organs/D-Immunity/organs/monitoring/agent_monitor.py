from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .metrics_collector import MetricsCollector

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for agent_monitor.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Agent Monitor ≡ Monitor
# 内涵 ≝ {Agent, Monitor}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, AgentMonitor)}
# 功能 ⊢ {Agent_Monitor, Init_Agent, Validate_Monitor}
# =============================================================================


"""
Agent 监控器

负责监控 Agent 蜂群状态、任务队列深度、Synapse 连接健康度等关键指标。
修复 DEFECT-M02: 8 项关键指标盲区
"""

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


class AgentState(Enum):
    """Agent 状态枚举"""

    ACTIVE = "active"
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"
    ERROR = "error"


class SynapseState(Enum):
    """Synapse 连接状态"""

    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    DEGRADED = "degraded"
    ERROR = "error"


@dataclass
class AgentInfo:
    """Agent 信息"""

    agent_id: str
    role: str
    state: AgentState
    last_heartbeat: float
    current_task: str | None = None
    tasks_completed: int = 0
    tasks_failed: int = 0
    created_at: float = field(default_factory=time.time)


@dataclass
class TaskQueueInfo:
    """任务队列信息"""

    queue_name: str
    pending_count: int
    processing_count: int
    failed_count: int
    avg_wait_time_ms: float
    max_depth_reached: int = 0


@dataclass
class SynapseInfo:
    """Synapse 连接信息"""

    synapse_id: str
    source_domain: str
    target_domain: str
    state: SynapseState
    latency_ms: float
    message_count: int = 0
    error_count: int = 0
    last_message_at: float | None = None


class AgentMonitor(BaseMembrane):
    """
    Agent 监控器

    职责:
    1. 监控 Agent 存活状态 (心跳检测)
    2. 监控任务队列深度
    3. 监控 Synapse 连接健康度
    4. 监控任务超时率
    5. 监控 LLM Token 配额消耗速率
    6. 报告指标到 MetricsCollector

    修复 GAP_ANALYSIS_REPORT.md 中识别的 8 项关键指标盲区
    """

    def __init__(self, metrics_collector: MetricsCollector | None = None) -> None:
        """
        super().__init__()
        初始化 Agent 监控器

        Args:
            metrics_collector: 指标采集器实例
        """
        self._metrics = metrics_collector or MetricsCollector()

        # Agent 状态追踪
        self._agents: dict[str, AgentInfo] = {}

        # 任务队列追踪
        self._task_queues: dict[str, TaskQueueInfo] = {}

        # Synapse 连接追踪
        self._synapses: dict[str, SynapseInfo] = {}

        # 指标记录时间窗口
        self._last_record_time = time.time()
        self._record_interval = 15  # 秒

        # Token 配额追踪
        self._token_consumed = 0
        self._token_last_reset = time.time()

        logger.info("AgentMonitor 已初始化")

    # =========================================================================
    # Agent 状态管理
    # =========================================================================

    def register_agent(
        self,
        agent_id: str,
        role: str,
        initial_state: AgentState = AgentState.IDLE,
    ) -> None:
        """注册 Agent"""
        self._agents[agent_id] = AgentInfo(
            agent_id=agent_id,
            role=role,
            state=initial_state,
            last_heartbeat=time.time(),
        )
        logger.info(f"Agent 已注册：{agent_id} (role={role})")

    def unregister_agent(self, agent_id: str) -> None:
        """注销 Agent"""
        if agent_id in self._agents:
            del self._agents[agent_id]
            logger.info(f"Agent 已注销：{agent_id}")

    def update_agent_state(
        self,
        agent_id: str,
        state: AgentState,
        current_task: str | None = None,
    ) -> None:
        """更新 Agent 状态"""
        if agent_id not in self._agents:
            logger.warning(f"Agent 不存在：{agent_id}")
            return

        agent = self._agents[agent_id]
        agent.state = state
        agent.last_heartbeat = time.time()
        if current_task:
            agent.current_task = current_task

        self._record_agent_metrics()

    def record_agent_heartbeat(self, agent_id: str) -> None:
        """记录 Agent 心跳"""
        if agent_id not in self._agents:
            logger.warning(f"Agent 不存在：{agent_id}")
            return

        self._agents[agent_id].last_heartbeat = time.time()
        self._record_agent_metrics()

    def get_offline_agents(self, timeout_seconds: int = 60) -> list[str]:
        """获取离线 Agent 列表"""
        now = time.time()
        offline = []

        for agent_id, agent in self._agents.items():
            if now - agent.last_heartbeat > timeout_seconds:
                offline.append(agent_id)
                logger.warning(f"Agent 离线检测：{agent_id} (超时 {timeout_seconds}s)")

        return offline

    # =========================================================================
    # 任务队列管理
    # =========================================================================

    def update_task_queue(self, queue_info: TaskQueueInfo) -> None:
        """更新任务队列信息"""
        self._task_queues[queue_info.queue_name] = queue_info
        self._record_queue_metrics()

    def get_queue_depth(self, queue_name: str) -> int:
        """获取队列深度"""
        if queue_name not in self._task_queues:
            return 0
        return self._task_queues[queue_name].pending_count

    def get_total_pending_tasks(self) -> int:
        """获取所有待处理任务数"""
        return sum(q.pending_count for q in self._task_queues.values())

    # =========================================================================
    # Synapse 连接管理
    # =========================================================================

    def register_synapse(self, synapse_info: SynapseInfo) -> None:
        """注册 Synapse 连接"""
        self._synapses[synapse_info.synapse_id] = synapse_info
        logger.info(f"Synapse 已注册：{synapse_info.synapse_id}")

    def update_synapse_latency(self, synapse_id: str, latency_ms: float) -> None:
        """更新 Synapse 延迟"""
        if synapse_id not in self._synapses:
            logger.warning(f"Synapse 不存在：{synapse_id}")
            return

        synapse = self._synapses[synapse_id]
        synapse.latency_ms = latency_ms
        synapse.last_message_at = time.time()

        # 延迟过高时标记为降级
        if latency_ms > 1000:
            synapse.state = SynapseState.DEGRADED
            logger.warning(f"Synapse 降级：{synapse_id} (延迟={latency_ms}ms)")

        self._record_synapse_metrics()

    def record_synapse_message(
        self,
        synapse_id: str,
        success: bool = True,
    ) -> None:
        """记录 Synapse 消息"""
        if synapse_id not in self._synapses:
            logger.warning(f"Synapse 不存在：{synapse_id}")
            return

        synapse = self._synapses[synapse_id]
        synapse.message_count += 1
        synapse.last_message_at = time.time()

        if not success:
            synapse.error_count += 1
            logger.error(f"Synapse 消息失败：{synapse_id}")

        self._record_synapse_metrics()

    def get_disconnected_synapses(self) -> list[str]:
        """获取断开的 Synapse 列表"""
        return [
            sid
            for sid, synapse in self._synapses.items()
            if synapse.state in (SynapseState.DISCONNECTED, SynapseState.ERROR)
        ]

    # =========================================================================
    # Token 配额管理
    # =========================================================================

    def record_token_consumption(self, tokens: int) -> None:
        """记录 Token 消耗"""
        self._token_consumed += tokens

        now = time.time()
        elapsed = now - self._token_last_reset

        # 每分钟记录一次消耗速率
        if elapsed >= 60:
            rate = self._token_consumed / elapsed
            self._metrics.record_metric(
                "biz.llm.token_consumption_rate",
                rate,
                "gauge",
                {"window": "1m"},
            )
            logger.debug(f"Token 消耗速率：{rate:.2f} tokens/s")

            self._token_consumed = 0
            self._token_last_reset = now

    # =========================================================================
    # 指标记录
    # =========================================================================

    def _record_agent_metrics(self) -> None:
        """记录 Agent 相关指标"""
        now = time.time()
        if now - self._last_record_time < self._record_interval:
            return

        active_count = sum(1 for a in self._agents.values() if a.state == AgentState.ACTIVE)
        idle_count = sum(1 for a in self._agents.values() if a.state == AgentState.IDLE)
        busy_count = sum(1 for a in self._agents.values() if a.state == AgentState.BUSY)
        offline_count = sum(1 for a in self._agents.values() if a.state == AgentState.OFFLINE)

        self._metrics.record_metric("biz.agent.active_count", active_count, "gauge")
        self._metrics.record_metric("biz.agent.idle_count", idle_count, "gauge")
        self._metrics.record_metric("biz.agent.busy_count", busy_count, "gauge")
        self._metrics.record_metric("biz.agent.offline_count", offline_count, "gauge")
        self._metrics.record_metric("biz.agent.total_count", len(self._agents), "gauge")

        self._last_record_time = now

    def _record_queue_metrics(self) -> None:
        """记录任务队列相关指标"""
        now = time.time()
        if now - self._last_record_time < self._record_interval:
            return

        total_pending = self.get_total_pending_tasks()
        total_processing = sum(q.processing_count for q in self._task_queues.values())
        total_failed = sum(q.failed_count for q in self._task_queues.values())

        self._metrics.record_metric("biz.task.pending_count", total_pending, "gauge")
        self._metrics.record_metric("biz.task.processing_count", total_processing, "gauge")
        self._metrics.record_metric("biz.task.failed_count", total_failed, "gauge")

        # 记录每个队列的深度
        for queue_name, queue in self._task_queues.items():
            self._metrics.record_metric(
                "biz.task.queue_depth",
                queue.pending_count,
                "gauge",
                {"queue": queue_name},
            )

        self._last_record_time = now

    def _record_synapse_metrics(self) -> None:
        """记录 Synapse 相关指标"""
        now = time.time()
        if now - self._last_record_time < self._record_interval:
            return

        connected_count = sum(
            1 for s in self._synapses.values() if s.state == SynapseState.CONNECTED
        )
        degraded_count = sum(1 for s in self._synapses.values() if s.state == SynapseState.DEGRADED)
        disconnected_count = sum(
            1
            for s in self._synapses.values()
            if s.state in (SynapseState.DISCONNECTED, SynapseState.ERROR)
        )

        avg_latency = (
            sum(s.latency_ms for s in self._synapses.values()) / len(self._synapses)
            if self._synapses
            else 0
        )

        self._metrics.record_metric("biz.synapse.connected_count", connected_count, "gauge")
        self._metrics.record_metric("biz.synapse.degraded_count", degraded_count, "gauge")
        self._metrics.record_metric("biz.synapse.disconnected_count", disconnected_count, "gauge")
        self._metrics.record_metric("biz.synapse.avg_latency_ms", avg_latency, "gauge")
        self._metrics.record_metric("biz.synapse.total_count", len(self._synapses), "gauge")

        self._last_record_time = now

    # =========================================================================
    # 健康检查
    # =========================================================================

    def get_health_status(self) -> dict[str, Any]:
        """获取监控器健康状态"""
        now = time.time()

        # 计算 Agent 健康度
        total_agents = len(self._agents)
        healthy_agents = sum(
            1
            for a in self._agents.values()
            if a.state not in (AgentState.OFFLINE, AgentState.ERROR)
        )
        agent_health = (healthy_agents / total_agents * 100) if total_agents > 0 else 100

        # 计算 Synapse 健康度
        total_synapses = len(self._synapses)
        healthy_synapses = sum(
            1
            for s in self._synapses.values()
            if s.state not in (SynapseState.DISCONNECTED, SynapseState.ERROR)
        )
        synapse_health = (healthy_synapses / total_synapses * 100) if total_synapses > 0 else 100

        # 计算队列健康度
        total_pending = self.get_total_pending_tasks()
        queue_health = max(0, 100 - (total_pending / 10))  # 每 10 个待处理任务扣 1 分

        # 综合健康评分
        overall_health = (agent_health + synapse_health + queue_health) / 3

        return {
            "overall_health": round(overall_health, 2),
            "agent_health": round(agent_health, 2),
            "synapse_health": round(synapse_health, 2),
            "queue_health": round(queue_health, 2),
            "timestamp": now,
            "summary": {
                "total_agents": total_agents,
                "active_agents": healthy_agents,
                "total_synapses": total_synapses,
                "healthy_synapses": healthy_synapses,
                "total_pending_tasks": total_pending,
            },
        }

    def get_status(self) -> dict[str, Any]:
        """获取监控器详细状态"""
        return {
            "agents": {
                agent_id: {
                    "role": agent.role,
                    "state": agent.state.value,
                    "last_heartbeat": agent.last_heartbeat,
                    "current_task": agent.current_task,
                }
                for agent_id, agent in self._agents.items()
            },
            "task_queues": {
                queue_name: {
                    "pending": queue.pending_count,
                    "processing": queue.processing_count,
                    "failed": queue.failed_count,
                }
                for queue_name, queue in self._task_queues.items()
            },
            "synapses": {
                synapse_id: {
                    "source": synapse.source_domain,
                    "target": synapse.target_domain,
                    "state": synapse.state.value,
                    "latency_ms": synapse.latency_ms,
                }
                for synapse_id, synapse in self._synapses.items()
            },
            "health": self.get_health_status(),
        }
