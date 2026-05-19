from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Cross-node router for distributing messages across registered BOS nodes.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cross Node Router ≡ Router
# 内涵 ≝ {Cross, Node, Router}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, CrossNodeRouter)}
# 功能 ⊢ {Cross_Node, Node_Router, Router_Init}
# =============================================================================
import asyncio
import json
import logging
import os
from collections.abc import Awaitable, Callable
from typing import Any

import httpx

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.cross_node_router")

# Constants
_DISPATCH_TIMEOUT_SECONDS = 30.0


async def _retry_with_backoff(
    fn: Callable[[], Awaitable[dict[str, Any] | None]],
    max_retries: int = 3,
    base_delay: float = 0.1,
) -> dict[str, Any] | None:
    """Retry *fn* with exponential back-off on transient network errors.

    Args:
        fn: Zero-argument async callable to retry.
        max_retries: Maximum number of attempts (default 3).
        base_delay: Base delay in seconds; actual delay is
            ``base_delay * 2 ** attempt`` (default 0.1 s → 0.1 / 0.2 / 0.4 s).

    Returns:
        The return value of *fn* on success.

    Raises:
        The last ``ConnectionError`` or ``TimeoutError`` if all attempts fail.
    """
    for attempt in range(max_retries):
        try:
            return await fn()
        except (ConnectionError, TimeoutError):
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(base_delay * (2**attempt))


class CrossNodeRouter(BaseMembrane):
    """
    负责将本地无法处理的 IntentParticle 通过 D-Gateway 派发到远程节点
    (Phase 2)
    """

    def __init__(self, node_registry: object | None = None) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/cross_node_router.py")
        self.registry = node_registry
        if not self.registry:
            # [PB-5] Load via facade to maintain layer isolation.
            try:
                from nucleus.Z_Microkernel.facades.node_registry_facade import (
                    get_node_registry_facade,
                )

                self.registry = get_node_registry_facade().get_registry()
            except (ImportError, AttributeError) as e:
                logger.error(f"Failed to load NodeRegistry via facade: {e}")

    async def dispatch_to_remote(
        self, task_payload: dict[str, Any], required_capability: str
    ) -> dict[str, Any] | None:
        """
        寻找具备 required_capability 的活跃远程节点并派发任务
        """
        if not self.registry:
            return None

        nodes = self.registry.get_active_nodes()
        target_node = None

        for node in nodes:
            try:
                caps = json.loads(node["capabilities"])
                # 简化检查：如果在 capabilities 的 values 列表里
                all_caps = []
                for v in caps.values():
                    if isinstance(v, list):
                        all_caps.extend(v)
                if required_capability in all_caps:
                    target_node = node
                    break
            except (json.JSONDecodeError, TypeError, KeyError):
                continue

        if not target_node:
            logger.warning(f"No active node found with capability: {required_capability}")
            return None

        ip = target_node["ip"]
        port = target_node["port"]
        url = f"http://{ip}:{port}/api/v1/tasks/dispatch"

        logger.info(
            f"🚀 [CrossNodeRouter] Dispatching task to remote node {target_node['node_id']} via {url}"
        )

        # Fetch cluster key — raise immediately if not configured (never fall back
        # to a hard-coded secret, as that would silently expose auth credentials).
        _cluster_key = os.environ.get("BOS_CLUSTER_KEY")
        if not _cluster_key:
            raise ValueError(
                "BOS_CLUSTER_KEY env var required for cross-node routing. "
                "Set it to a strong random secret before starting the gateway."
            )
        headers = {"Authorization": f"Bearer {_cluster_key}"}

        async def _do_dispatch() -> dict[str, Any] | None:
            async with httpx.AsyncClient(timeout=30.0) as client:
                try:
                    response = await client.post(url, json=task_payload, headers=headers)
                except httpx.ConnectError as exc:
                    raise ConnectionError(str(exc)) from exc
                except httpx.TimeoutException as exc:
                    raise TimeoutError(str(exc)) from exc
                if response.status_code == 200:
                    return response.json().get("data")
                logger.error(f"Remote dispatch failed with {response.status_code}: {response.text}")
                return None

        try:
            return await _retry_with_backoff(_do_dispatch)
        except (ConnectionError, TimeoutError, httpx.HTTPError, OSError) as e:
            logger.error(f"Error communicating with remote node: {e}")

        return None
