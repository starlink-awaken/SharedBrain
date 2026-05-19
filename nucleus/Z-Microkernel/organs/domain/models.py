from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for models.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================


"""
Domain Communication Models

Core data models for inter-domain communication.
"""

import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)


class MessageType(Enum):
    """消息类型枚举"""

    EVENT = "event"
    COMMAND = "command"
    QUERY = "query"
    RESPONSE = "response"
    ERROR = "error"


class MessagePriority(Enum):
    """消息优先级枚举"""

    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


@dataclass
class DomainMessage:
    """
    域间通信消息基类

    Attributes:
        id: 消息唯一标识
        source_domain: 源域名称
        target_domain: 目标域名称
        message_type: 消息类型
        priority: 消息优先级
        payload: 消息载荷
        timestamp: 消息创建时间
        correlation_id: 关联 ID，用于追踪相关消息
        causation_id: 原因 ID，标识触发此消息的上游消息
        metadata: 额外元数据
        ttl_seconds: 消息生存时间 (秒)
    """

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_domain: str = ""
    target_domain: str = ""
    message_type: MessageType = MessageType.EVENT
    priority: MessagePriority = MessagePriority.NORMAL
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    correlation_id: str | None = None
    causation_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    ttl_seconds: int = 300

    def __post_init__(self) -> None:
        """后处理初始化"""
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "source_domain": self.source_domain,
            "target_domain": self.target_domain,
            "message_type": self.message_type.value,
            "priority": self.priority.value,
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat(),
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
            "metadata": self.metadata,
            "ttl_seconds": self.ttl_seconds,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DomainMessage:
        """从字典创建"""
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            source_domain=data.get("source_domain", ""),
            target_domain=data.get("target_domain", ""),
            message_type=MessageType(data.get("message_type", "event")),
            priority=MessagePriority(data.get("priority", 1)),
            payload=data.get("payload", {}),
            timestamp=datetime.fromisoformat(data["timestamp"])
            if "timestamp" in data
            else datetime.now(),
            correlation_id=data.get("correlation_id"),
            causation_id=data.get("causation_id"),
            metadata=data.get("metadata", {}),
            ttl_seconds=data.get("ttl_seconds", 300),
        )

    def with_correlation(self, correlation_id: str) -> DomainMessage:
        """设置关联 ID"""
        self.correlation_id = correlation_id
        return self

    def with_causation(self, causation_id: str) -> DomainMessage:
        """设置原因 ID"""
        self.causation_id = causation_id
        return self

    def with_metadata(self, key: str, value: Any) -> DomainMessage:
        """添加元数据"""
        self.metadata[key] = value
        return self

    def is_expired(self) -> bool:
        """检查消息是否过期"""
        elapsed = (datetime.now() - self.timestamp).total_seconds()
        return elapsed > self.ttl_seconds


@dataclass
class DomainRegistration:
    """域注册信息"""

    domain_id: str
    name: str
    version: str
    description: str = ""
    owner: str = ""
    endpoints: dict[str, str] = field(default_factory=dict)
    capabilities: list = field(default_factory=list)
    registered_at: datetime = field(default_factory=datetime.now)
    is_active: bool = True

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "domain_id": self.domain_id,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "owner": self.owner,
            "endpoints": self.endpoints,
            "capabilities": self.capabilities,
            "registered_at": self.registered_at.isoformat(),
            "is_active": self.is_active,
        }


@dataclass
class ServiceDefinition:
    """服务定义"""

    service_id: str
    domain_id: str
    name: str
    version: str
    endpoint: str
    protocol: str = "http"
    description: str = ""
    parameters: list = field(default_factory=list)
    return_type: str = "any"

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "service_id": self.service_id,
            "domain_id": self.domain_id,
            "name": self.name,
            "version": self.version,
            "endpoint": self.endpoint,
            "protocol": self.protocol,
            "description": self.description,
            "parameters": self.parameters,
            "return_type": self.return_type,
        }
