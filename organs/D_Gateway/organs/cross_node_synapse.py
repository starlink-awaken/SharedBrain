"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: organs/D-Gateway/AGENTS.md
Layer: L3
Summary: 'RemoteSynapseProxy — wraps a remote BOS node as a local ISynapseWorker.'
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cross Node Synapse ≡ Module
# 内涵 ≝ {Cross, Node, Synapse}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, CrossNodeSynapse)}
# 功能 ⊢ {Cross_Node, Node_Synapse, Synapse_Init}
# =============================================================================
# 🔌 RemoteSynapseProxy (M3-T2)
# 职责: 将远程 BOS 节点包装为本地 ISynapseWorker 接口，
#       使 SynapseRouter 无需感知网络边界即可路由到跨节点 Worker。
import asyncio
import logging
import time

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)


class RemoteSynapseProxy(BaseMembrane):
    """
    ISynapseWorker implementation that delegates to a remote BOS node via FederationRouter.

    The three required methods of the ISynapseWorker contract:
        describe()   → cached AgentCard
        accept(env)  → FederationRouter.route_to_node(node_id, envelope)
        heartbeat()  → HTTP /health check
    """

    def __init__(
        self,
        node_id: str,
        federation_router: FederationRouter,  # noqa: F821
        cached_agent_card: dict | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/cross_node_synapse.py")
        self._node_id = node_id
        self._router = federation_router
        self._cached_card = cached_agent_card or {}
        self._last_heartbeat: float = 0.0

    # ── ISynapseWorker interface ───────────────────────────────────────────────

    def describe(self) -> dict:
        """Return cached AgentCard (refreshed on heartbeat)."""
        return dict(self._cached_card)

    def accept(self, envelope: object) -> dict:
        """Forward envelope to remote node; return Receipt dict."""
        return self._router.route_to_node_sync(self._node_id, envelope)

    def heartbeat(self) -> bool:
        """Ping remote node /health; update last_heartbeat on success."""
        try:
            coro = self._router.health_check(self._node_id)
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = None
            if loop and loop.is_running():
                import concurrent.futures

                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                    ok = pool.submit(asyncio.run, coro).result()
            else:
                ok = asyncio.run(coro)
            if ok:
                self._last_heartbeat = time.monotonic()
            return ok
        except (TimeoutError, OSError, RuntimeError) as exc:
            _log.warning("RemoteSynapseProxy heartbeat failed for %s: %s", self._node_id, exc)
            return False

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def node_id(self) -> str:
        return self._node_id

    @property
    def synapse_id(self) -> str:
        return f"remote:{self._node_id}"

    @property
    def last_heartbeat(self) -> float:
        return self._last_heartbeat
