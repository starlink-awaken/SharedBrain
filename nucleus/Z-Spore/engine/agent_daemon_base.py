"""
---
Type: Framework
Status: ACTIVE
Version: 1.2.0
Owner: '@Gemini-CLI'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] AGENT_DAEMON_WITH_HANDOVER"
---
"""
# 🤖 Agent 守护进程基类 (Agent Daemon Base v1.2.0)
# 职责: 提供注册、持活、任务监听及成果自动回执 (Handover) 功能。

import os
import time
import threading
import traceback
import abc
import json
from typing import Dict, Any, List, Optional
import importlib.util
import sys

class AgentDaemonBase(abc.ABC):
    def __init__(
        self,
        agent_id: str,
        persona: str,
        capabilities: List[str],
        heartbeat_interval: float = 10.0,
        poll_interval: float = 2.0,
    ):
        self.agent_id = agent_id
        self.persona = persona
        self.capabilities = capabilities
        self.heartbeat_interval = heartbeat_interval
        self.poll_interval = poll_interval

        self.instance_id: Optional[str] = None
        self.running = False
        self._stop_event = threading.Event()
        self.current_load = 0

        # [物理补丁] 挂载路径
        self.root = os.environ.get("BOS_ROOT", os.getcwd())
        sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs"))
        
        from bos_agent_router_bridge import agent_receive, agent_ack, agent_send
        self._mcp_receive = agent_receive
        self._mcp_ack = agent_ack
        self._mcp_send = agent_send

    @abc.abstractmethod
    def process_task(self, task_payload: Dict[str, Any]) -> Dict[str, Any]: pass

    def send_handover(self, target: str, summary: str, content: Any, phase: int = 4):
        """主动向其他 Agent 发送处理成果"""
        return self._mcp_send(
            source=self.agent_id,
            target=target,
            phase=phase,
            summary=summary,
            content=content
        )

    def _poll_mcp(self):
        messages = self._mcp_receive(target=self.agent_id)
        for msg in (messages or []):
            msg_id = msg.get("id")
            print(f"[>] {self.agent_id} received: {msg.get('summary')}")
            try:
                self.current_load += 1
                payload = msg.get("content")
                if isinstance(payload, str): 
                    payload = {"content": payload, "summary": msg.get("summary")}
                
                # 注入元数据
                payload["_source_msg_id"] = msg_id
                payload["_caller"] = msg.get("source")

                result = self.process_task(payload)
                
                # 自动回执逻辑：如果 result 包含 handover 字典，则自动发送
                if result.get("handover"):
                    h = result["handover"]
                    self.send_handover(
                        target=h.get("target", msg.get("source")),
                        summary=h.get("summary", f"Re: {msg.get('summary')}"),
                        content=h.get("content", result),
                        phase=h.get("phase", 4)
                    )
                
                self._mcp_ack(msg_id)
                print(f"[+] Task {msg_id} done.")
            except Exception as e:
                print(f"[!] Task {msg_id} error: {e}")
                traceback.print_exc()
            finally:
                self.current_load -= 1

    def run(self):
        from capability_registry import CapabilityRegistry, AgentCard
        registry = CapabilityRegistry()
        card = AgentCard(agent_id=self.agent_id, agent_instance_id=None, persona=self.persona, capabilities=self.capabilities)
        self.instance_id = registry.register(card)
        self.running = True
        print(f"[*] {self.agent_id} [{self.instance_id}] is AWAKE.")
        
        last_hb = 0
        try:
            while not self._stop_event.is_set():
                if time.time() - last_hb >= self.heartbeat_interval:
                    registry.heartbeat(self.instance_id, {"load": self.current_load})
                    last_hb = time.time()
                self._poll_mcp()
                time.sleep(self.poll_interval)
        except KeyboardInterrupt: pass
        finally:
            registry.deregister(self.instance_id)

if __name__ == "__main__": pass
