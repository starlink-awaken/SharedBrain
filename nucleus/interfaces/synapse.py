"""
---
Type: Interface
Status: ACTIVE
Layer: Z-Microkernel
Summary: Universal Synapse Architecture Interfaces — ISynapseWorker, MessageEnvelope, AgentCard
Authority: AGENTS.md
---

MessageEnvelope protocol:
- eu_budget: EU units authorized for this task (≥0, validated in __post_init__)
- context_hash: auto-generated SHA-256 of payload if not provided
- payload: arbitrary JSON-serializable dict
- TTL is not enforced at interface level; workers must check timestamp
"""

__all__ = ["ISynapseWorker", "AgentCard", "MessageEnvelope", "Receipt"]

import hashlib
import json
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentCard:
    """Agent capability card"""

    capabilities: list[str]
    cost_class: str  # e.g., 'low', 'medium', 'high'
    mode: str  # e.g., 'active', 'passive'
    max_eu_budget: float = 100.0


@dataclass
class Receipt:
    """Receipt for accepting a task"""

    envelope_id: str
    status: str = "ACCEPTED"
    timestamp: float = field(default_factory=time.time)
    reason: str = ""  # Rejection reason if status != ACCEPTED
    estimated_eu: float = 0.0  # Estimated EU consumption


@dataclass
class MessageEnvelope:
    """Universal Message Envelope for Synapse Communication"""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source: str = ""
    target: str = ""
    type: str = "COMMAND"  # COMMAND, EVENT, RECEIPT, RESULT, ERROR
    payload: dict[str, Any] = field(default_factory=dict)
    context_hash: str = ""
    eu_budget: float = 0.0
    ttl: int = 0

    def __post_init__(self) -> None:
        if self.eu_budget < 0:
            raise ValueError(f"eu_budget must be >= 0, got {self.eu_budget}")
        if not self.context_hash:
            self.context_hash = hashlib.sha256(
                json.dumps(self.payload, sort_keys=True, default=str).encode()
            ).hexdigest()[:16]


class ISynapseWorker(ABC):
    """Base interface for all Synapse Workers"""

    @abstractmethod
    def describe(self) -> AgentCard:
        """返回描述该 Worker 身份和能力的 AgentCard。

        由 SynapseRegistry 在注册时调用，也可随时查询。
        实现方应返回稳定（幂等）的描述信息，字段不应随状态变化。

        Returns:
            AgentCard: 包含 capabilities、cost_class、mode、max_eu_budget
                字段的身份描述卡。capabilities 列表不应为空。
        """

    @abstractmethod
    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """接受一条消息信封并执行（或排队执行）其中的任务。

        实现方应验证 EU 预算，超出则返回拒绝 Receipt。
        所有错误情况应返回 ``Receipt(status='REJECTED', reason=...)``
        而非抛出异常，以保证调用方可统一处理结果。

        Args:
            envelope: MessageEnvelope，包含 id、payload、eu_budget、
                source、target、type 及 context_hash 字段。
                ``eu_budget`` 必须 >= 0（由 MessageEnvelope.__post_init__ 保证）。

        Returns:
            Receipt: 若接受，``status='ACCEPTED'`` 并附 ``envelope_id``
                与 ``estimated_eu``；若拒绝，``status='REJECTED'``
                并附 ``reason`` 说明拒绝原因。

        Raises:
            无 — 所有错误情况通过 Receipt 返回，不抛出异常。
                若实现方抛出异常，调用方应将其视为不可恢复错误。
        """

    @abstractmethod
    def heartbeat(self) -> dict[str, Any]:
        """返回当前健康状态和负载指标快照。

        由 SynapseRegistry 定期调用以进行健康监控和负载均衡决策。
        此方法应是轻量且快速的（< 10ms），不应执行 I/O 操作。

        Returns:
            dict，至少包含以下键：

            - ``status`` (str): ``'healthy'`` | ``'degraded'`` | ``'overloaded'``
            - ``current_load`` (float): 0.0–1.0 的归一化负载系数
            - ``active_tasks`` (int): 当前正在执行的任务数量

            实现方可附加额外的诊断字段（如 ``remaining_eu``、
            ``queue_depth``），但上述三个键为必须项。
        """

    async def execute(self, envelope: "MessageEnvelope") -> "MessageEnvelope":
        """Execute a task and return the result envelope.

        Alias for accept() with structured result. Default implementation raises
        NotImplementedError. Override in subclasses that support async execution
        workflows.  Not declared abstract so existing ISynapseWorker subclasses
        are not broken by this addition.
        """
        raise NotImplementedError(f"{type(self).__name__}.execute() is not implemented")
