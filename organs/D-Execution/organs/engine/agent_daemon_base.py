"""
---
Type: Framework
Status: ACTIVE
Version: 1.3.0
Owner: '@Gemini-CLI'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] ARTERIAL_DAEMON_ACTIVE"
Summary: 'Agent 守护进程基类 v1.3：集成大动脉反馈闭环，自动将执行结果转化为物理经验回报。'
---
"""
# 🤖 Agent 守护进程基类 (Agent Daemon Base v1.3.0)
# 职责: 提供注册、持活、任务监听、成果自动回执及物理经验反馈。

import os
import time
import threading
import traceback
import abc
import json
import sqlite3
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

        # 环境接驳
        self.root = os.environ.get("BOS_ROOT", os.getcwd())
        sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs"))
        sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs/sovereign_shield"))
        sys.path.append(os.path.join(self.root, "nucleus/Z-Spore/engine"))
        sys.path.append(os.path.join(self.root, "organs/D-Economy/organs"))
        
        from bos_agent_router_bridge import agent_receive, agent_ack, agent_send
        self._mcp_receive = agent_receive
        self._mcp_ack = agent_ack
        self._mcp_send = agent_send

        # 🛡️ 规则拦截器接驳
        try:
            from rule_interceptor import interceptor_instance
            self._interceptor = interceptor_instance
        except ImportError:
            self._interceptor = None

    @abc.abstractmethod
    def process_task(self, task_payload: Dict[str, Any]) -> Dict[str, Any]: pass

    def send_handover(self, target: str, summary: str, content: Any, phase: int = 4):
        return self._mcp_send(self.agent_id, target, phase, summary, content)

    def _poll_mcp(self):
        messages = self._mcp_receive(target=self.agent_id)
        for msg in (messages or []):
            msg_id = msg.get("id")
            summary = msg.get("summary", "Unknown Task")
            print(f"[>] {self.agent_id} received: {summary}")
            start_t = time.time()
            try:
                self.current_load += 1
                payload = msg.get("content")
                if isinstance(payload, str): 
                    payload = {"content": payload, "summary": summary}
                
                payload["_source_msg_id"] = msg_id
                payload["_caller"] = msg.get("source")

                # 🛡️ 事前审计 (Pre-Audit)
                if self._interceptor:
                    if not self._interceptor.audit_pre_action(self.agent_id, "process_task", {"summary": summary, "payload": payload}):
                        print(f"🚫 [Shield] Task {msg_id} blocked by pre-audit.")
                        self._report_experience(msg_id, {"status": "BLOCKED", "reason": "Pre-Audit Failed"}, 0, payload=payload)
                        self._mcp_ack(msg_id)
                        continue

                # 执行物理任务
                result = self.process_task(payload)
                duration = (time.time() - start_t) * 1000
                
                # 🛡️ 事后审计 (Post-Audit)
                if self._interceptor:
                    self._interceptor.audit_post_action(self.agent_id, "process_task", result)

                # 1. 自动发送成果回执
                if result.get("handover"):
                    h = result["handover"]
                    self.send_handover(
                        target=h.get("target", msg.get("source")),
                        summary=h.get("summary", f"Re: {msg.get('summary')}"),
                        content=h.get("content", result),
                        phase=h.get("phase", 4)
                    )
                
                # 2. [核心] 大动脉经验反馈
                self._report_experience(msg_id, result, duration, payload=payload)
                
                self._mcp_ack(msg_id)
                print(f"[+] Task {msg_id} done ({duration:.1f}ms).")
            except Exception as e:
                print(f"[!] Task {msg_id} error: {e}")
                self._report_experience(msg_id, {"status": "ERROR", "message": str(e)}, 0, payload=payload)
                traceback.print_exc()
            finally:
                self.current_load -= 1

    def _report_experience(self, task_id: str, result: Dict, duration: float, payload: Dict = None):
        """将执行结果物理同步至 D-Execution 任务表与 Reward 引擎"""
        try:
            # 优先使用 payload 中明确标注的业务 TaskID
            real_task_id = task_id
            if payload and "TaskID:" in payload.get("content", ""):
                import re
                match = re.search(r"TaskID:\s*([a-f0-9\-]+|VIS-[0-9]+)", payload.get("content", ""))
                if match: real_task_id = match.group(1)

            db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
            if not os.path.exists(db_path): return
            
            conn = sqlite3.connect(db_path)
            status = "SUCCESS" if result.get("status") == "SUCCESS" else "FAILED"
            conn.execute(
                "UPDATE tasks SET status=?, assigned_worker=?, feedback=?, updated_at=? WHERE id=?",
                (status, self.instance_id, json.dumps(result), time.time(), real_task_id)
            )
            conn.commit()
            conn.close()
            print(f"📊 [Arterial] 任务状态已上链: {real_task_id} -> {status}")
        except Exception as e:
            print(f"⚠️ [Arterial] 反馈失败: {e}")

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
