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
# Federation Protocol ≡ Module
# 内涵 ≝ {Federation, Protocol}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FederationProtocol)}
# 功能 ⊢ {Federation_Protocol, Init_Federation, Validate_Protocol}
# =============================================================================

"""
---
Type: Interface
Layer: L2
Domain: Z-Gateway
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [federation, protocol, p2p, distributed]
---

联邦协议接口 - B-OS 跨节点通信标准

定义FamilyHiveNetwork和CollectiveMind的通信协议
"""


from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any


class FederationEventType(StrEnum):
    """联邦事件类型"""
    HEARTBEAT = "heartbeat"
    STATE_SYNC = "state_sync"
    KNOWLEDGE_SHARE = "knowledge_share"
    DELIBERATION = "deliberation"
    CONSENSUS = "consensus"
    HEALING = "healing"


@dataclass
class FederationEvent:
    """联邦事件

    跨节点传播的基本事件单元
    """
    event_id: str
    event_type: FederationEventType
    source_node: str
    target_nodes: list[str]  # 空列表表示广播
    payload: dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    ttl: int = 3  # 跳数限制，防止无限传播
    signature: str | None = None  # 节点签名


@dataclass
class NodeIdentity:
    """节点身份

    联邦网络中的节点标识
    """
    node_id: str
    public_key: str
    endpoint: str  # 连接地址
    capabilities: list[str] = field(default_factory=list)
    trust_level: float = 0.0  # 0-1
    last_seen: datetime = field(default_factory=datetime.utcnow)


class IFederationProtocol(ABC):
    """联邦协议接口

    实现跨节点的P2P通信、状态同步和共识达成。

    Implementations:
    - WebSocketFederation: WebSocket-based
    - Libp2pFederation: libp2p-based
    - MQTTFederation: MQTT-based for IoT scenarios
    """

    @abstractmethod
    async def join_network(self, bootstrap_nodes: list[str]) -> bool:
        """加入联邦网络

        Args:
            bootstrap_nodes: 种子节点地址列表

        Returns:
            是否成功加入网络
        """
        ...

    @abstractmethod
    async def leave_network(self) -> None:
        """离开联邦网络

        优雅地断开连接，通知邻居节点
        """
        ...

    @abstractmethod
    async def broadcast(self, event: FederationEvent) -> int:
        """广播事件到网络

        Args:
            event: 要传播的事件

        Returns:
            成功发送的节点数
        """
        ...

    @abstractmethod
    async def send_to(self, node_id: str, event: FederationEvent) -> bool:
        """发送事件到指定节点

        Args:
            node_id: 目标节点ID
            event: 要发送的事件

        Returns:
            是否发送成功
        """
        ...

    @abstractmethod
    async def receive(self) -> AsyncIterator[FederationEvent]:
        """接收事件流

        Yields:
            来自其他节点的事件
        """
        ...

    @abstractmethod
    async def get_peers(self) -> list[NodeIdentity]:
        """获取已连接的节点列表

        Returns:
            邻居节点身份列表
        """
        ...

    @abstractmethod
    async def reconcile_state(self, local_state: dict[str, Any]) -> dict[str, Any]:
        """与网络协调状态

        使用CRDT或其他无冲突复制算法合并状态。

        Args:
            local_state: 本地状态

        Returns:
            协调后的合并状态
        """
        ...


class IFederationSecurity(ABC):
    """联邦安全接口

    处理跨节点通信的认证和加密
    """

    @abstractmethod
    async def sign_event(self, event: FederationEvent) -> str:
        """为事件签名

        Returns:
            事件签名
        """
        ...

    @abstractmethod
    async def verify_event(self, event: FederationEvent) -> bool:
        """验证事件签名

        Returns:
            签名是否有效
        """
        ...

    @abstractmethod
    async def encrypt_payload(
        self,
        payload: dict[str, Any],
        recipient_key: str
    ) -> bytes:
        """加密消息内容

        Args:
            payload: 消息载荷
            recipient_key: 接收者公钥

        Returns:
            加密后的数据
        """
        ...

    @abstractmethod
    async def decrypt_payload(self, encrypted: bytes) -> dict[str, Any]:
        """解密消息内容

        Args:
            encrypted: 加密数据

        Returns:
            解密后的载荷
        """
        ...
