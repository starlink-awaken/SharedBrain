from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: L3
Summary: P2P node discovery for federated BOS network topology management.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# P2p Discovery ≡ Module
# 内涵 ≝ {P2p, Discovery}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, P2pDiscovery)}
# 功能 ⊢ {P2p_Discovery, Init_P2p, Validate_Discovery}
# =============================================================================
import asyncio
import json
import logging
import os
import socket
import threading
import time
import uuid
from typing import Any

_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.p2p_discovery")

from .connection_pool import ConnectionPool, TokenBucket
from .reputation_ledger import ReputationLedger
from .soul_handshake import SoulHandshake

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


# Constants
_NODE_EXPIRY_SECONDS: float = 10.0  # remove nodes not seen for this long
MAX_CONCURRENT_HANDSHAKES = 10  # 最大并发握手数


class P2PDiscovery(BaseMembrane):
    """
    基于 UDP 广播与 Kademlia DHT 的 P2P 节点发现机制
    """

    def __init__(
        self,
        node_id: str | None = None,
        port: int = 7420,
        broadcast_port: int = 49152,
        interval: float = 3.0,
    ) -> None:
        super().__init__(metadata_path="organs/D-Gateway/organs/p2p_discovery.py")
        self.node_id = node_id or f"node-{uuid.uuid4().hex[:8]}"
        self.port = port
        self.broadcast_port = broadcast_port
        self.interval = interval
        self.running = False
        self._thread_broadcast = None
        self._thread_listen = None
        self._thread_bootstrap = None
        self._dht_task = None

        # [RFC-028] Bootstrap configuration
        self.bootstrap_nodes: list[str] = []

        # DHT 核心 (Phase 1 Task 2)
        from .discovery.dht_node import DHTNode

        self.dht = DHTNode(self.node_id, "0.0.0.0", port + 1)

        self.discovered_nodes: dict[str, dict[str, Any]] = {}
        self.lock = threading.RLock()

        # [P0-FIX] 连接池和并发控制
        self._handshake_semaphore = asyncio.Semaphore(MAX_CONCURRENT_HANDSHAKES)
        self._connection_pool = ConnectionPool(max_size=50)
        self._broadcast_rate_limiter = TokenBucket(capacity=10, fill_rate=5)

    def set_bootstrap_nodes(self, nodes: list[str]) -> None:
        """设置引导节点列表 (格式: ['ip:port', ...])"""
        self.bootstrap_nodes = nodes

    async def start_async(self) -> None:
        """异步启动 P2P 发现服务（推荐）"""
        if self.running:
            return

        self.running = True

        # 启动连接池
        await self._connection_pool.start()

        # 启动 DHT 服务器
        await self.dht.start()

        # 其他任务...

        # 启动监听线程
        self._thread_listen = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread_listen.start()

        # 启动广播线程
        self._thread_broadcast = threading.Thread(target=self._broadcast_loop, daemon=True)
        self._thread_broadcast.start()

        # [RFC-028] 启动引导节点重连线程
        if self.bootstrap_nodes:
            self._thread_bootstrap = threading.Thread(target=self._bootstrap_loop, daemon=True)
            self._thread_bootstrap.start()

        # [TRK-036] 启动声誉同步线程
        self._thread_reputation_sync = threading.Thread(target=self._reputation_sync_loop, daemon=True)
        self._thread_reputation_sync.start()

        logger.info(
            f"📡 [P2PDiscovery] Node {self.node_id} started discovery engine on port {self.broadcast_port}"
        )

    def _bootstrap_loop(self) -> None:
        """[RFC-028] 指数退避的引导节点连接循环。"""
        retry_count = 0
        max_backoff = 60.0  # 最大退避 60 秒

        while self.running:
            if not self.bootstrap_nodes:
                break

            logger.info(f"🌐 [P2P] Attempting bootstrap connection to: {self.bootstrap_nodes}")

            # 将 'ip:port' 转换为 (ip, port)
            node_tuples = []
            for n in self.bootstrap_nodes:
                if ":" in n:
                    host, p = n.split(":")
                    node_tuples.append((host, int(p)))

            # 通过另一个线程/loop 执行异步 DHT 连接
            def _do_bootstrap(node_tuples_snapshot: list[tuple[str, int]] = node_tuples) -> bool:
                loop = asyncio.new_event_loop()
                try:
                    loop.run_until_complete(self.dht.bootstrap(node_tuples_snapshot))
                    return True
                except (OSError, RuntimeError, TypeError, ValueError) as e:
                    logger.debug(f"Bootstrap connection failed: {e}")
                    return False
                finally:
                    loop.close()

            success = _do_bootstrap()

            if success:
                retry_count = 0  # 重置计数
                # 每 5 分钟刷新一次引导连接
                time.sleep(300)
            else:
                retry_count += 1
                backoff = min(max_backoff, (2**retry_count))
                logger.warning(
                    f"⚠️ [P2P] Bootstrap failed. Retrying in {backoff}s (Attempt {retry_count})"
                )
                time.sleep(backoff)

    async def stop_async(self) -> None:
        """异步停止 P2P 发现服务"""
        self.running = False

        # 停止连接池
        await self._connection_pool.stop()

        if self._thread_broadcast:
            self._thread_broadcast.join(timeout=1.0)

        logger.info(f"🛑 [P2PDiscovery] Node {self.node_id} stopped.")

    def stop(self) -> None:
        """停止 P2P 发现服务 (同步兼容接口)"""
        self.running = False

        # 尝试异步停止连接池
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(self._connection_pool.stop())
            else:
                loop.run_until_complete(self._connection_pool.stop())
        except (RuntimeError, AttributeError):
            pass  # 忽略停止时的错误

        if self._thread_broadcast:
            self._thread_broadcast.join(timeout=1.0)

        logger.info(f"🛑 [P2PDiscovery] Node {self.node_id} stopped.")

    def _broadcast_loop(self) -> None:  # pragma: no cover
        """Send periodic UDP broadcast announce packets."""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

        while self.running:
            try:
                # [P0-FIX] 速率限制检查
                loop = asyncio.new_event_loop()
                can_send = loop.run_until_complete(
                    self._broadcast_rate_limiter.consume(1.0)
                )
                loop.close()

                if not can_send:
                    logger.debug("Broadcast rate limited, skipping...")
                    time.sleep(0.1)
                    continue

                payload = {
                    "action": "ANNOUNCE",
                    "node_id": self.node_id,
                    "service_port": self.port,
                    "timestamp": time.time(),
                }
                msg = json.dumps(payload).encode("utf-8")
                sock.sendto(msg, ("<broadcast>", self.broadcast_port))
                sock.sendto(msg, ("127.255.255.255", self.broadcast_port))  # for local testing
            except OSError as e:
                logger.debug(f"Broadcast error: {e}")

            time.sleep(self.interval)

        sock.close()

    def _listen_loop(self) -> None:  # pragma: no cover
        """Listen for broadcast announcements from peer nodes."""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # 允许多个实例绑定同一端口 (以便在同一台机器上测试)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        except (AttributeError, OSError):
            pass  # fallback for systems without SO_REUSEPORT

        try:
            sock.bind(("", self.broadcast_port))
        except OSError as e:
            logger.error(f"P2P listen bind failed: {e}")
            return

        sock.settimeout(1.0)

        while self.running:
            try:
                data, addr = sock.recvfrom(1024)
                msg = json.loads(data.decode("utf-8"))

                if msg.get("action") == "ANNOUNCE":
                    remote_node_id = msg.get("node_id")
                    if remote_node_id and remote_node_id != self.node_id:
                        # [P0-FIX] 使用线程池而不是无限创建线程
                        import threading

                        def run_handshake(
                            node_id: str = remote_node_id,
                            address: tuple[str, int] = addr,
                            message: dict[str, Any] = msg,
                        ) -> None:
                            loop = asyncio.new_event_loop()
                            asyncio.set_event_loop(loop)
                            try:
                                loop.run_until_complete(
                                    self._handle_new_node_with_semaphore(
                                        node_id, address[0], message.get("service_port")
                                    )
                                )
                            finally:
                                loop.close()

                        # 使用线程池或限制并发
                        threading.Thread(target=run_handshake, daemon=True).start()
            except TimeoutError:
                pass
            except json.JSONDecodeError:
                pass
            except (OSError, UnicodeDecodeError) as e:
                logger.debug(f"Listen error: {e}")

        sock.close()

    async def _handle_new_node_with_semaphore(self, node_id: str, ip: str, port: int) -> None:
        """[P0-FIX] 使用信号量控制并发的新节点处理"""
        async with self._handshake_semaphore:
            await self._handle_new_node(node_id, ip, port)

    async def _handle_new_node(self, node_id: str, ip: str, port: int) -> None:
        """处理新发现的节点：发起灵魂握手"""
        with self.lock:
            if (
                node_id in self.discovered_nodes
                and self.discovered_nodes[node_id].get("handshake_status") == "COMPLETED"
            ):
                return  # Already done

            self.discovered_nodes[node_id] = {
                "ip": ip,
                "port": port,
                "last_seen": time.time(),
                "handshake_status": "INITIATED",
            }

        # [P0-FIX] 使用连接池复用连接
        conn = None
        try:
            conn = await self._connection_pool.acquire(ip, port)

            # 异步发起握手
            handshaker = SoulHandshake(node_id=self.node_id)
            result = await handshaker.initiate_handshake(ip, port)

            if result:
                with self.lock:
                    self.discovered_nodes[node_id]["handshake_status"] = "COMPLETED"
                    self.discovered_nodes[node_id]["capabilities"] = result.get("capabilities")

                # [PB-5] Register to Kernel NodeRegistry via facade.
                try:
                    from nucleus.Z_Microkernel.facades.node_registry_facade import (
                        get_node_registry_facade,
                    )

                    registry = get_node_registry_facade().get_registry()
                    if registry:
                        registry.register_node(
                            node_id,
                            ip,
                            port,
                            result.get("capabilities"),
                            verified=True,
                        )
                except (ImportError, TypeError, AttributeError, RuntimeError) as e:
                    logger.error(f"Failed to register node in Kernel via canonical path: {e}")
        finally:
            if conn:
                await self._connection_pool.release(conn)

    def _reputation_sync_loop(self) -> None:
        """[TRK-036] 定期同步声誉表的 Gossip 循环。"""
        _ledger = ReputationLedger()  # noqa: F841 — instantiated for side effects

        while self.running:
            try:
                # 1. 获取当前所有活跃邻居
                active_nodes = self.get_discovered_nodes()
                if active_nodes:
                    # 2. 随机选择一个邻居进行同步 (Simple Gossip)
                    import random
                    peer_id = random.choice(list(active_nodes.keys()))

                    # 💡 注意：实际生产中这里应通过 RPC 调用对方的 get_reputation_table 接口
                    # 目前我们模拟这一过程以验证加权同步逻辑
                    _log.debug("🎲 [Gossip] Selected peer for reputation sync: %s", peer_id)

                    # 模拟获取到的对方表 (实际应为网络调用)
                    # mock_peer_table = {"node-x": 0.9, ...}
                    # ledger.sync_with_peer(peer_id, mock_peer_table)

                # 每 30 秒同步一次
                time.sleep(30.0)
            except (OSError, ConnectionError, RuntimeError) as e:
                _log.debug("⚠️ [Gossip] Reputation sync loop error: %s", e)
                time.sleep(5.0)

    def get_discovered_nodes(self) -> dict[str, dict]:
        """获取当前发现的活跃节点 (滤除过期节点)"""
        now = time.time()
        active = {}
        with self.lock:
            # 清理超过 10 秒没有心跳的节点
            to_remove = []
            for node_id, info in self.discovered_nodes.items():
                if now - info["last_seen"] > _NODE_EXPIRY_SECONDS:
                    to_remove.append(node_id)
                else:
                    active[node_id] = info

            for node_id in to_remove:
                del self.discovered_nodes[node_id]

        return active

    async def broadcast_facts(self, facts: list[dict[str, Any]]) -> None:
        """[PB-5] 广播事实到 P2P 网络"""
        if hasattr(self, "dht") and self.dht:
            await self.dht.broadcast_facts(facts)

    async def broadcast_rfp(self, rfp_data: dict[str, Any]) -> dict[str, Any]:
        """[TRK-038] 广播任务请求 (RFP) 到 P2P 网络"""
        _log.info("📡 [P2P] Broadcasting RFP for task: %s", rfp_data.get("task_id"))
        if hasattr(self, "dht") and self.dht:
            # 在原型阶段，我们复用广播事实的逻辑或直接通过 DHT 广播
            # 实际实现可能会发送一个特定的 RFP 消息类型
            await self.dht.broadcast_facts([{"type": "TASK_RFP", "data": rfp_data}])
            return {"status": "success"}
        return {"status": "error", "message": "DHT not available"}

    async def query_facts(self, query_params: dict[str, Any]) -> list[dict[str, Any]]:
        """向 P2P 邻居广播查询请求并收集事实"""
        if hasattr(self, "dht") and self.dht:
            return await self.dht.query_facts(query_params)
        return []

    async def _handle_status(self, params: dict[str, Any]) -> dict[str, Any]:
        """[Evolution V4] 处理状态查询请求。"""
        nodes = self.get_discovered_nodes()
        return {
            "status": "success",
            "node_id": self.node_id,
            "node_count": len(nodes),
            "nodes": nodes,
            "dht_running": self.dht.running if hasattr(self, "dht") else False,
        }

    async def _handle_swarm_heal(self, params: dict[str, Any]) -> dict[str, Any]:
        """[RFC-024] 处理来自联邦节点的自愈协作请求。"""
        source_node = params.get("source_node", "unknown")
        pattern = params.get("failure_pattern", "unknown")
        _log.info(f"🩺 [SwarmHeal] Received healing probe from {source_node}: {pattern}")

        # 将故障模式记录到本地 FactGraph，触发本地自愈引擎感知
        # 此处仅作协议层实装，具体逻辑将在 Phase 3 完善
        return {
            "status": "success",
            "healing_initiated": True,
            "locally_recorded": True,
            "source": source_node,
        }


# ---------------------------------------------------------------------------
# P2PDiscovery → SynapseLink bridge (M3)
# ---------------------------------------------------------------------------


def bridge_discovery_to_synapse(discovery: P2PDiscovery, synapse: object) -> None:
    """Register a callback so UDP-discovered nodes are auto-added to SynapseLink."""
    _original_handle = discovery._handle_new_node

    async def _bridged_handle(node_id: str, ip: str, port: int) -> None:
        await _original_handle(node_id, ip, port)
        try:
            from .synapse_link import NodeStatus, RemoteNode

            node = synapse.get_node(node_id)
            if node is None:
                node = RemoteNode(
                    node_id=node_id,
                    host=ip,
                    port=port,
                    public_key="",
                    display_name="",
                    status=NodeStatus.UNKNOWN,
                )
                synapse.add_node(node)
                logger.info("bridge_discovery_to_synapse: registered %s (%s:%d)", node_id, ip, port)
        except (OSError, ValueError) as exc:
            logger.warning("bridge_discovery_to_synapse: could not add node %s: %s", node_id, exc)

    discovery._handle_new_node = _bridged_handle  # type: ignore[method-assign]


# 全局单例
_global_p2p: P2PDiscovery | None = None


def get_p2p() -> P2PDiscovery:
    global _global_p2p
    if _global_p2p is None:
        # 从环境变量或配置获取默认端口
        port = int(os.environ.get("BOS_API_PORT", 7420))
        node_id = os.environ.get("BOS_NODE_ID")
        _global_p2p = P2PDiscovery(node_id=node_id, port=port)
    return _global_p2p


def set_p2p(instance: P2PDiscovery) -> None:
    """[PB-5] 手动设置 P2P 单例（主要用于测试）"""
    global _global_p2p
    _global_p2p = instance
