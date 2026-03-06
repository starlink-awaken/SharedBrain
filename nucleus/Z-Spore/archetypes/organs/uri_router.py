# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Interface
Status: SCAFFOLD
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L3
Constraint: "[!!] URI_ROUTER_INTERFACE_ONLY"
---
"""
# 🗺️ URI 路由接口 (URI Router Interface)
# 职责: 负责 `bos://` 协议的逻辑寻址，实现从 [语义路径] 到 [物理实例] 的映射。

import logging
from abc import ABC, abstractmethod

_log = logging.getLogger(__name__)


class IURIRouter(ABC):
    @abstractmethod
    def resolve_uri(self, uri: str) -> str | None:
        """将 bos:// 格式的逻辑地址解析为物理 Instance ID 或端点 URL"""
        raise NotImplementedError

    @abstractmethod
    def register_route(self, pattern: str, target_id: str) -> bool:
        """动态绑定语义通配符与物理节点"""
        raise NotImplementedError


class URIRouterProxy(IURIRouter):
    """
    IURIRouter 的代理实现——委托给 D-Execution BosURIRouter。

    允许在 Z-Spore 层引用 bos:// 路由能力，而不直接耦合到 D-Execution。
    """

    def __init__(self, synapse_registry=None):
        from organs.D_Execution.organs.uri_router import BosURIRouter
        self._inner = BosURIRouter(synapse_registry=synapse_registry)

    def resolve_uri(self, uri: str) -> str | None:
        return self._inner.resolve_uri(uri)

    def register_route(self, pattern: str, target_id: str) -> bool:
        return self._inner.register_route(pattern, target_id)
