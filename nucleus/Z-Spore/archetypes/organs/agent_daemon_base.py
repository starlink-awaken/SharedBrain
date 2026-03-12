from __future__ import annotations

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
Type: Framework
Status: ACTIVE
Version: 1.0.0
Owner: '@Claude-Code'
Authority: AGENTS.md
Layer: L2
Constraint: "[!!] AGENT_DAEMON_AUTONOMY"
Summary: 'Base class for all B-OS Agent daemons — registration, heartbeat, and task polling'
---
"""
# 🤖 Agent 守护进程基类 (Agent Daemon Base)
# 职责: 为所有接入 B-OS 的 Agent 提供统一的注册、持活与任务监听框架。

import abc
import logging
import threading
import time
import traceback
from typing import Any

_log = logging.getLogger(__name__)

__all__ = ["AgentDaemonBase"]

# ---------------------------------------------------------------------------
# Lazy singleton: avoids path-dependent importlib hacks at module import time.
# ---------------------------------------------------------------------------
_registry_instance = None


def _get_registry():
    """Return the shared CapabilityRegistry singleton, created lazily."""
    global _registry_instance
    if _registry_instance is None:
        try:
            from nucleus.Z_Microkernel.mesh.synapse.registry import (
                SynapseRegistry,  # type: ignore[import]
            )
            _registry_instance = SynapseRegistry.get_instance()
        except ImportError:
            import os
            import sys as _sys
            _organs_path = os.path.join(
                os.environ.get("BOS_ROOT", "."), "nucleus/Z-Microkernel/organs"
            )
            if _organs_path not in _sys.path:
                _sys.path.append(_organs_path)
            from capability_registry import CapabilityRegistry as _CR  # type: ignore[import]
            _registry_instance = _CR()
    return _registry_instance


class AgentDaemonBase(abc.ABC):
    """B-OS 边缘节点的通用持活外壳。

    子类只需实现 process_task(payload) 即可接入 B-OS 的 A2A 社会。
    """

    def __init__(
        self,
        agent_id: str,
        persona: str,
        capabilities: list[str],
        heartbeat_interval: float = 10.0,
        poll_interval: float = 2.0,
    ):
        self.agent_id = agent_id
        self.persona = persona
        self.capabilities = capabilities
        self.heartbeat_interval = heartbeat_interval
        self.poll_interval = poll_interval

        self.instance_id: str | None = None
        self.registry = _get_registry()
        self.running = False
        self._stop_event = threading.Event()

        # 负载跟踪
        self.current_load = 0
        self.max_concurrency = 1  # 默认单线程

        # MCP 路由系统 (通过 B-OS 环境变量或默认路径接入)
        # 实际生产中应从 bos_agent_router_bridge 导入，若无则使用外部注入。
        try:
            from bos_agent_router_bridge import agent_ack, agent_receive

            self._mcp_receive = agent_receive
            self._mcp_ack = agent_ack
        except ImportError:
            # 默认空函数，允许外部通过属性注入或测试 Mock
            self._mcp_receive = lambda target: []
            self._mcp_ack = lambda msg_id: True

    @abc.abstractmethod
    def process_task(self, task_payload: dict[str, Any]) -> dict[str, Any]:
        """具体的任务处理逻辑，由子类实现。"""
        pass

    def _register_self(self) -> None:
        """向能力注册中心登记。"""
        try:
            from nucleus.Z_Microkernel.mesh.synapse.registry import (
                AgentCard,  # type: ignore[import]
            )
        except ImportError:
            from capability_registry import AgentCard  # type: ignore[import]
        card = AgentCard(
            agent_id=self.agent_id,
            agent_instance_id=None,  # 由注册中心分配
            persona=self.persona,
            capabilities=self.capabilities,
            max_concurrency=self.max_concurrency,
        )
        self.instance_id = self.registry.register(card)
        _log.info(f"[*] {self.agent_id} registered. Instance ID: {self.instance_id}")

    def _send_heartbeat(self) -> None:
        """发送心跳与当前负载。"""
        if self.instance_id:
            payload = {"current_load": self.current_load, "timestamp": time.time()}
            self.registry.heartbeat(self.instance_id, payload)

    def _poll_mcp(self) -> None:
        """轮询 MCP 收件箱。"""
        # 使用 agent_id 还是 instance_id 作为收件人？
        # 根据 Symphony 协议，目前 agent_id 是主要路由键。
        messages = self._mcp_receive(target=self.agent_id)
        if not messages:
            return

        # 注意：bos-agent-router 返回的是字符串列表或解析后的字典，取决于实装。
        # 这里假设它返回消息字典。
        for msg in messages:
            msg_id = msg.get("id")
            _log.info(f"[>] {self.agent_id} received task: {msg_id}")

            # 标记已读 (可选，根据协议)

            try:
                self.current_load += 1
                self.process_task(msg.get("content"))
                # 任务完成后发送 ACK
                self._mcp_ack(msg_id)
                _log.info(f"[+] Task {msg_id} processed successfully.")
            except Exception as e:  # noqa: BLE001 — calls process_task handler (user-defined); cannot predict exception types
                _log.info(f"[!] Task {msg_id} failed: {e}")
                traceback.print_exc()
            finally:
                self.current_load = max(0, self.current_load - 1)

    def run(self) -> None:
        """主循环框架。"""
        self.running = True
        self._register_self()

        last_heartbeat = 0

        _log.info(f"[*] {self.agent_id} daemon started. Listening for tasks...")

        try:
            while not self._stop_event.is_set():
                now = time.time()

                # 1. 心跳持活
                if now - last_heartbeat >= self.heartbeat_interval:
                    self._send_heartbeat()
                    last_heartbeat = now

                # 2. 任务轮询
                self._poll_mcp()

                # 3. 休眠
                time.sleep(self.poll_interval)

        except KeyboardInterrupt:
            _log.info(f"[*] {self.agent_id} received interrupt.")
        finally:
            self.stop()

    def stop(self) -> None:
        """优雅退出。"""
        _log.info(f"[*] Stopping {self.agent_id} daemon...")
        self._stop_event.set()
        self.running = False
        if self.instance_id:
            # 实际上 CapabilityRegistry 应该有 deregister 逻辑
            self.registry.deregister(self.instance_id)


if __name__ == "__main__":
    # 演示代码
    class MockAgent(AgentDaemonBase):
        def process_task(self, payload):
            _log.info(f"Processing: {payload}")
            return {"status": "ok"}

    # agent = MockAgent("Claude-Code-Worker", "Construction Unit", ["code.*"])
    # agent.run()
    pass
