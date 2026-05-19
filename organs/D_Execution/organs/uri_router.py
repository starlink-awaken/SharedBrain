from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import fnmatch
import logging
import re
from abc import abstractmethod

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Interface
Status: SCAFFOLD
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L3
Constraint: "[!!] URI_ROUTER_INTERFACE_ONLY"
---
"""
# 🗺️ URI 路由接口 (URI Router Interface)
# 职责: 负责 `bos://` 协议的逻辑寻址，实现从 [语义路径] 到 [物理实例] 的映射。

_log = logging.getLogger(__name__)


class IURIRouter(BaseMembrane):
    @abstractmethod
    def resolve_uri(self, uri: str) -> str | None:
        """将 bos:// 格式的逻辑地址解析为物理 Instance ID 或端点 URL"""
        ...

    @abstractmethod
    def register_route(self, pattern: str, target_id: str) -> bool:
        """动态绑定语义通配符与物理节点"""
        ...


class BosURIRouter(IURIRouter, BaseMembrane):
    """
    bos:// 协议具体路由实现。

    URI 格式：bos://{domain}/{resource}/{action}

    解析步骤：
    1. 正则解析三段结构
    2. fnmatch 匹配静态路由表 self._routes
    3. fallback → SynapseRegistry.discover(required_capabilities=[f"{domain}.{resource}"])
    """

    _BOS_PATTERN = re.compile(r"^bos://([^/]+)/([^/]+)/([^/]+)$")

    def __init__(self, synapse_registry: object | None = None) -> None:
        super().__init__()
        self._routes: dict[str, str] = {}
        self._registry = synapse_registry

    def resolve_uri(self, uri: str) -> str | None:
        """将 bos:// URI 解析为 worker/instance ID。"""
        m = self._BOS_PATTERN.match(uri)
        if not m:
            _log.warning("Invalid bos:// URI: %s", uri)
            return None

        domain, resource, action = m.group(1), m.group(2), m.group(3)
        path = f"{domain}/{resource}/{action}"

        # 1. 静态路由表（支持 fnmatch 通配符）
        for pattern, target_id in self._routes.items():
            if fnmatch.fnmatch(path, pattern):
                _log.debug("URI %s matched static route %s → %s", uri, pattern, target_id)
                return target_id

        # 2. SynapseRegistry fallback
        if self._registry is not None:
            capability = f"{domain}.{resource}"
            try:
                records = self._registry.discover(required_capabilities=[capability])
                if records:
                    target_id = records[0].synapse_id
                    _log.debug("URI %s resolved via registry → %s", uri, target_id)
                    return target_id
            except (TypeError, ValueError, AttributeError) as exc:
                _log.warning("Registry lookup failed for %s: %s", uri, exc)

        _log.warning("No route found for URI: %s", uri)
        return None

    def register_route(self, pattern: str, target_id: str) -> bool:
        """注册静态路由规则（支持 fnmatch 通配符）。"""
        self._routes[pattern] = target_id
        _log.debug("Registered route %s → %s", pattern, target_id)
        return True


# ---------------------------------------------------------------------------
# Cross-node URI support (M3-T3)
# bos://node-{node_id}/{domain}/{resource}/{action}
# ---------------------------------------------------------------------------


class CrossNodeURIRouter(BosURIRouter, BaseMembrane):
    """
    Extends BosURIRouter to handle cross-node bos:// URIs.

    URI format:  bos://node-{node_id}/{domain}/{resource}/{action}

    Resolution order:
    1. Detect ``node-`` prefix in domain segment
    2. Delegate to FederationRouter.route_to_node(node_id, envelope)
    3. Fall back to standard BosURIRouter resolution for local URIs
    """

    _CROSS_NODE_PATTERN = re.compile(r"^bos://node-([^/]+)/([^/]+)/([^/]+)/([^/]+)$")

    def __init__(
        self, federation_router: object | None = None, synapse_registry: object | None = None
    ) -> None:
        super().__init__(synapse_registry=synapse_registry)
        self._federation = federation_router

    def resolve_uri(self, uri: str) -> str | None:
        """
        Resolve a bos:// URI.  Cross-node URIs are routed via FederationRouter;
        local URIs fall back to the parent BosURIRouter implementation.
        """
        m = self._CROSS_NODE_PATTERN.match(uri)
        if m:
            node_id = m.group(1)
            _domain, _resource, _action = m.group(2), m.group(3), m.group(4)
            if self._federation is not None:
                _log.debug("Cross-node URI %s → node %s", uri, node_id)
                # Return a synthetic target id so callers can dispatch
                return f"node:{node_id}"
            _log.warning("Cross-node URI %s but no FederationRouter configured", uri)
            return None

        # Local URI — standard resolution
        return super().resolve_uri(uri)

    def route_cross_node(self, uri: str, envelope: object) -> dict[str, object]:
        """
        High-level helper: parse cross-node URI and forward envelope via FederationRouter.
        Returns the receipt dict from the remote node.
        """
        m = self._CROSS_NODE_PATTERN.match(uri)
        if not m:
            return {"status": "error", "error": f"Not a cross-node URI: {uri}"}
        node_id = m.group(1)
        if self._federation is None:
            return {"status": "error", "error": "No FederationRouter configured"}
        return self._federation.route_to_node_sync(node_id, envelope)
