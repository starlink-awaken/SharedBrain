"""

---

Type: Interface

Status: ACTIVE

Version: 2.0.0

Owner: '@Gemini-CLI'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] URI_ROUTER_INTERFACE_ONLY"

Summary: 'IURIRouter re-exported from D-Execution canonical location'

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🗺️ URI 路由接口 (URI Router Interface)
# 职责: 负责 `bos://` 协议的逻辑寻址，实现从 [语义路径] 到 [物理实例] 的映射。
#
# IURIRouter is defined canonically in organs.D_Execution.organs.uri_router.
# This module re-exports it so Z-Spore archetypes can depend on the interface
# without introducing a circular dependency on the full D-Execution domain.
import importlib
import logging

_log = logging.getLogger(__name__)

__all__ = ["IURIRouter", "URIRouterProxy"]

try:
    IURIRouter = importlib.import_module("organs.D_Execution.organs.uri_router").IURIRouter
except (ImportError, AttributeError):
    # Fallback: define locally if D-Execution is not yet available
    from abc import ABC, abstractmethod

    class IURIRouter(ABC):  # type: ignore[no-redef]
        """Fallback ABC when nucleus.interfaces / D-Execution are not yet available.

        Defines the minimal contract for bos:// URI routing:
        - ``resolve_uri`` maps a logical bos:// address to a physical instance ID or URL.
        - ``register_route`` dynamically binds a semantic wildcard to a physical node.
        """

        @abstractmethod
        def resolve_uri(self, uri: str) -> str | None:
            """将 bos:// 格式的逻辑地址解析为物理 Instance ID 或端点 URL"""
            ...

        @abstractmethod
        def register_route(self, pattern: str, target_id: str) -> bool:
            """动态绑定语义通配符与物理节点"""
            ...


class URIRouterProxy(IURIRouter):
    """
    IURIRouter 的代理实现——委托给 D-Execution BosURIRouter。

    允许在 Z-Spore 层引用 bos:// 路由能力，而不直接耦合到 D-Execution。
    """

    def __init__(self, synapse_registry=None):
        try:
            bos_uri_router = importlib.import_module(
                "organs.D_Execution.organs.uri_router"
            ).BosURIRouter
            self._inner = bos_uri_router(synapse_registry=synapse_registry)
        except (ImportError, AttributeError):
            _log.debug("D-Execution BosURIRouter unavailable — URIRouterProxy inert")
            self._inner = None

    def resolve_uri(self, uri: str) -> str | None:
        if self._inner is None:
            return None
        return self._inner.resolve_uri(uri)

    def register_route(self, pattern: str, target_id: str) -> bool:
        if self._inner is None:
            return False
        return self._inner.register_route(pattern, target_id)
