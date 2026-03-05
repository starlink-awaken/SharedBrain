"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: '[!!] P2P_DISCOVERY'
Summary: 'P2P 节点发现引擎 - 基于 UDP 广播'
---
"""
import json
import logging
import socket
import threading
import time
from typing import Any

logger = logging.getLogger("bos.p2p_discovery")

class P2PDiscovery:
    """
    基于 UDP 广播的 P2P 节点发现机制 (Phase 1 Task 1)
    """

    def __init__(self, node_id: str, port: int, broadcast_port: int = 49152, interval: float = 3.0):
        self.node_id = node_id
        self.port = port
        self.broadcast_port = broadcast_port
        self.interval = interval
        self.running = False
        self._thread_broadcast = None
        self._thread_listen = None

        self.discovered_nodes: dict[str, dict[str, Any]] = {}
        self.lock = threading.RLock()

    def start(self):
        """启动 P2P 发现服务"""
        if self.running:
            return

        self.running = True

        # 启动监听线程
        self._thread_listen = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread_listen.start()

        # 启动广播线程
        self._thread_broadcast = threading.Thread(target=self._broadcast_loop, daemon=True)
        self._thread_broadcast.start()

        logger.info(f"📡 [P2PDiscovery] Node {self.node_id} started discovery engine on port {self.broadcast_port}")

    def stop(self):
        """停止 P2P 发现服务"""
        self.running = False
        if self._thread_broadcast:
            self._thread_broadcast.join(timeout=1.0)
        if self._thread_listen:
            # 停止接收可能需要发个 dummy message 让 recvfrom 解阻塞，但作为 daemon 随主进程退出也行
            pass

        logger.info(f"🛑 [P2PDiscovery] Node {self.node_id} stopped.")

    def _broadcast_loop(self):
        """定期发送 UDP 广播"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

        while self.running:
            try:
                payload = {
                    "action": "ANNOUNCE",
                    "node_id": self.node_id,
                    "service_port": self.port,
                    "timestamp": time.time()
                }
                msg = json.dumps(payload).encode('utf-8')
                sock.sendto(msg, ('<broadcast>', self.broadcast_port))
                sock.sendto(msg, ('127.255.255.255', self.broadcast_port)) # for local testing
            except Exception as e:
                logger.debug(f"Broadcast error: {e}")

            time.sleep(self.interval)

        sock.close()

    def _listen_loop(self):
        """监听其他节点的广播"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # 允许多个实例绑定同一端口 (以便在同一台机器上测试)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)

        try:
            sock.bind(('', self.broadcast_port))
        except Exception as e:
            logger.error(f"P2P listen bind failed: {e}")
            return

        sock.settimeout(1.0)

        while self.running:
            try:
                data, addr = sock.recvfrom(1024)
                msg = json.loads(data.decode('utf-8'))

                if msg.get("action") == "ANNOUNCE":
                    remote_node_id = msg.get("node_id")
                    if remote_node_id and remote_node_id != self.node_id:
                        with self.lock:
                            # 记录或更新节点信息
                            self.discovered_nodes[remote_node_id] = {
                                "ip": addr[0],
                                "port": msg.get("service_port"),
                                "last_seen": time.time()
                            }
            except TimeoutError:
                pass
            except json.JSONDecodeError:
                pass
            except Exception as e:
                logger.debug(f"Listen error: {e}")

        sock.close()

    def get_discovered_nodes(self) -> dict[str, dict]:
        """获取当前发现的活跃节点 (滤除过期节点)"""
        now = time.time()
        active = {}
        with self.lock:
            # 清理超过 10 秒没有心跳的节点
            to_remove = []
            for node_id, info in self.discovered_nodes.items():
                if now - info["last_seen"] > 10.0:
                    to_remove.append(node_id)
                else:
                    active[node_id] = info

            for node_id in to_remove:
                del self.discovered_nodes[node_id]

        return active
