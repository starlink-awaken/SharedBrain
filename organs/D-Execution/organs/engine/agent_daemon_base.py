import abc
import json
import logging
import os
import sqlite3
import sys
import threading
import time
import traceback
from typing import Any

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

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

_log = logging.getLogger(__name__)

try:
    from nucleus.interfaces.synapse import (
        AgentCard as SynapseAgentCard,
    )
    from nucleus.interfaces.synapse import (
        ISynapseWorker,
        MessageEnvelope,
        Receipt,
    )

    _HAS_SYNAPSE = True
except ImportError:
    try:
        import os as _os
        import sys as _sys

        _sys.path.insert(0, _os.path.join(_os.getcwd(), "nucleus/interfaces"))
        from synapse import (
            AgentCard as SynapseAgentCard,
        )
        from synapse import (
            ISynapseWorker,
            MessageEnvelope,
            Receipt,
        )

        _HAS_SYNAPSE = True
    except ImportError:
        ISynapseWorker = object
        SynapseAgentCard = None
        MessageEnvelope = None
        Receipt = None
        _HAS_SYNAPSE = False


class AgentDaemonBase(ISynapseWorker):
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
        self.running = False
        self._stop_event = threading.Event()
        self.current_load = 0
        self.current_eu = 100.0  # Default starting EU

        # 环境接驳
        self.root = os.environ.get("BOS_ROOT", os.getcwd())
        sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs"))
        sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs/sovereign_shield"))
        sys.path.append(os.path.join(self.root, "nucleus/Z-Spore/engine"))
        sys.path.append(os.path.join(self.root, "organs/D-Economy/organs"))
        sys.path.append(os.path.join(self.root, "organs/D-Execution"))
        sys.path.append(os.path.join(self.root, "organs/D-Immunity/organs"))

        # Validate BOS_ROOT
        if not os.path.isabs(self.root):
            _log.info(
                "CRITICAL: BOS_ROOT is not absolute. Falling back to os.getcwd(). This is a security risk."
            )
            self.root = os.getcwd()

        from bos_agent_router_bridge import (
            agent_ack,
            agent_receive,
            agent_receive_envelopes,
            agent_send,
            agent_send_envelope,
        )

        self._mcp_receive = agent_receive
        self._mcp_ack = agent_ack
        self._mcp_send = agent_send
        self._mcp_receive_envelopes = agent_receive_envelopes
        self._mcp_send_envelope = agent_send_envelope

        # 🛡️ 规则拦截器接驳
        try:
            from rule_interceptor import interceptor_instance

            self._interceptor = interceptor_instance
        except ImportError:
            self._interceptor = None

        # 工作空间管理器（懒加载）
        self._workspace_manager = None
        self._syntax_auditor = None

    @abc.abstractmethod
    def process_task(self, task_payload: dict[str, Any]) -> dict[str, Any]:
        pass

    # ── ISynapseWorker contract ─────────────────────────────────────────
    def describe(self) -> "SynapseAgentCard":
        """Return ISynapseWorker capability card."""
        if SynapseAgentCard is None:
            return None  # type: ignore[return-value]
        return SynapseAgentCard(
            capabilities=self.capabilities,
            cost_class="medium",
            mode="active",
            max_eu_budget=self.current_eu,
        )

    def accept(self, envelope: "MessageEnvelope") -> "Receipt":
        """Validate EU budget and accept task."""
        if Receipt is None:
            return None  # type: ignore[return-value]
        if envelope.eu_budget > self.current_eu:
            raise ValueError(f"Insufficient EU. Need {envelope.eu_budget}, have {self.current_eu}")
        return Receipt(envelope_id=envelope.id)

    def heartbeat(self) -> dict[str, Any]:
        """Return current agent health status."""
        return {
            "agent_id": self.agent_id,
            "load": self.current_load,
            "health": "healthy",
            "remaining_eu": self.current_eu,
        }

    # ────────────────────────────────────────────────────────────────────

    def send_handover(self, target: str, summary: str, content: Any, phase: int = 4):
        return self._mcp_send(self.agent_id, target, phase, summary, content)

    def _execute_task_in_sandbox(
        self,
        payload: dict[str, Any],
        msg_id: str,
        summary: str,
    ) -> tuple[dict[str, Any], float]:
        """在沙盒中执行任务并返回结果和持续时间（毫秒）"""
        start_t = time.time()
        # 获取工作空间管理器
        manager = self._get_workspace_manager()
        # 使用 msg_id 作为任务 ID
        task_id = f"task-{msg_id}"
        # 创建沙盒（默认全部可写）
        sandbox = manager.create_sandbox(
            agent_id=self.agent_id,
            task_id=task_id,
            writable_patterns=None,  # 全部可写
        )

        diff = None
        try:
            with sandbox:
                # 将沙盒私有路径注入 payload，避免 os.chdir() 的线程不安全问题
                payload["_sandbox_path"] = str(sandbox.private_path)
                # 执行任务
                result = self.process_task(payload)
            # 沙盒退出后，提交到 staging，生成 diff
            diff = sandbox.exit()
            # 审计 staging 中的变更
            if diff.has_changes:
                auditor = self._get_syntax_auditor()
                staging_path = sandbox.staging_path
                # 检查每个变更文件
                for rel_path in diff.added_files + diff.modified_files:
                    file_path = staging_path / rel_path
                    audit_result = auditor.audit(file_path=str(file_path))
                    if not audit_result.is_valid:
                        # 审计失败，清理 staging 并引发异常
                        sandbox.cleanup()
                        manager.cleanup_staging(diff.staging_id)
                        raise RuntimeError(
                            f"Syntax audit failed for {rel_path}: {audit_result.error_msg}"
                        )
                # 审计文件命名
                for rel_path in diff.added_files + diff.modified_files:
                    file_path = staging_path / rel_path
                    naming_result = auditor.audit_file_naming(str(file_path))
                    if not naming_result.is_valid:
                        sandbox.cleanup()
                        manager.cleanup_staging(diff.staging_id)
                        raise RuntimeError(
                            f"File naming audit failed for {rel_path}: {naming_result.error_msg}"
                        )
                # 审计通过，可以合并到 master（可选）
                # manager.merge_to_master(diff.staging_id)
            # 返回成功结果
            return result, (time.time() - start_t) * 1000
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            # 异常时清理沙盒
            if sandbox is not None:
                sandbox.cleanup()
            if diff is not None and hasattr(diff, "staging_id"):
                manager.cleanup_staging(diff.staging_id)
            raise e

    def _poll_mcp(self):
        # Try receiving envelopes first
        envelopes = self._mcp_receive_envelopes(target=self.agent_id)
        for env in envelopes or []:
            msg_id = env.id
            payload = env.payload
            summary = (
                payload.get("summary", "Unknown Task")
                if isinstance(payload, dict)
                else str(payload)
            )

            _log.info(f"[>] {self.agent_id} received: {summary}")
            time.time()
            try:
                self.current_load += 1
                if isinstance(payload, str):
                    payload = {"content": payload, "summary": summary}

                payload["_source_msg_id"] = msg_id
                payload["_caller"] = env.source

                # 🛡️ 代谢检查 (Metabolism Check)
                if hasattr(self, "accept"):
                    try:
                        self.accept(env)
                        self.current_eu -= env.eu_budget
                        _log.info(
                            f"🔋 [Metabolism] Deducted {env.eu_budget} EU. Remaining: {self.current_eu}"
                        )
                    except ValueError as e:
                        _log.info(f"🚫 [EU Exhausted] Task {msg_id} rejected: {e}")
                        self._report_experience(msg_id, {"status": "REJECTED", "reason": str(e)}, 0)
                        self._mcp_ack(msg_id)
                        continue

                # 🛡️ 事前审计 (Pre-Audit)
                if self._interceptor:
                    if not self._interceptor.audit_pre_action(
                        self.agent_id, "process_task", {"summary": summary, "payload": payload}
                    ):
                        _log.info(f"🚫 [Shield] Task {msg_id} blocked by pre-audit.")
                        self._report_experience(
                            msg_id,
                            {"status": "BLOCKED", "reason": "Pre-Audit Failed"},
                            0,
                            payload=payload,
                        )
                        self._mcp_ack(msg_id)
                        continue

                # 在沙盒中执行任务
                result, duration = self._execute_task_in_sandbox(payload, msg_id, summary)

                # 🛡️ 事后审计 (Post-Audit)
                if self._interceptor:
                    self._interceptor.audit_post_action(self.agent_id, "process_task", result)

                # 1. 自动发送成果回执
                if result.get("handover"):
                    h = result["handover"]
                    from nucleus.interfaces.synapse import MessageEnvelope

                    reply_env = MessageEnvelope(
                        source=self.agent_id,
                        target=h.get("target", env.source),
                        type="RESULT",
                        payload={
                            "summary": h.get("summary", f"Re: {summary}"),
                            "content": h.get("content", result),
                        },
                    )
                    self._mcp_send_envelope(reply_env)

                # 2. [核心] 大动脉经验反馈
                self._report_experience(msg_id, result, duration, payload=payload)

                self._mcp_ack(msg_id)
                _log.info(f"[+] Task {msg_id} done ({duration:.1f}ms).")
            except (TypeError, ValueError, AttributeError) as e:
                _log.info(f"[!] Task {msg_id} error: {e}")
                self._report_experience(
                    msg_id, {"status": "ERROR", "message": str(e)}, 0, payload=payload
                )
                traceback.print_exc()
            finally:
                self.current_load = max(0, self.current_load - 1)

    def _report_experience(self, task_id: str, result: dict, duration: float, payload: dict = None):
        """将执行结果物理同步至 D-Execution 任务表与 Reward 引擎"""
        try:
            # 优先使用 payload 中明确标注的业务 TaskID
            real_task_id = task_id
            if payload and "TaskID:" in payload.get("content", ""):
                import re

                match = re.search(r"TaskID:\s*([a-f0-9\-]+|VIS-[0-9]+)", payload.get("content", ""))
                if match:
                    real_task_id = match.group(1)

            db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
            if not os.path.exists(db_path):
                return

            conn = sqlite3.connect(db_path)
            status = "SUCCESS" if result.get("status") == "SUCCESS" else "FAILED"
            conn.execute(
                "UPDATE tasks SET status=?, assigned_worker=?, feedback=?, updated_at=? WHERE id=?",
                (status, self.instance_id, json.dumps(result), time.time(), real_task_id),
            )
            conn.commit()
            conn.close()
            _log.info(f"📊 [Arterial] 任务状态已上链: {real_task_id} -> {status}")
        except sqlite3.Error as e:
            _log.info(f"⚠️ [Arterial] 反馈失败: {e}")

    def _get_workspace_manager(self):
        """获取工作空间管理器实例（懒加载）"""
        if self._workspace_manager is None:
            from pathlib import Path

            from workspace_manager import WorkspaceManager

            master_path = Path(self.root)
            self._workspace_manager = WorkspaceManager(master_path=master_path)
        return self._workspace_manager

    def _get_syntax_auditor(self):
        """获取语法审计器实例（懒加载）"""
        if self._syntax_auditor is None:
            import importlib.util
            import sys
            from pathlib import Path

            # 构造语法审计器模块路径
            auditor_path = (
                Path(self.root) / "organs" / "D-Immunity" / "organs" / "syntax_auditor.py"
            )
            spec = importlib.util.spec_from_file_location("syntax_auditor", auditor_path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Cannot load syntax auditor from {auditor_path}")
            module = importlib.util.module_from_spec(spec)
            sys.modules["syntax_auditor"] = module
            spec.loader.exec_module(module)
            self._syntax_auditor = module.SyntaxAuditor()
        return self._syntax_auditor

    def run(self):
        from capability_registry import AgentCard as RegistryCard
        from capability_registry import CapabilityRegistry

        registry = CapabilityRegistry()
        card = RegistryCard(
            agent_id=self.agent_id,
            agent_instance_id=None,
            persona=self.persona,
            capabilities=self.capabilities,
        )
        self.instance_id = registry.register(card)
        # Also register with SynapseRegistry for unified routing
        self._synapse_id = None
        try:
            from synapse_registry import get_synapse_registry

            self._synapse_id = get_synapse_registry().register(self)
            _log.info(f"[Synapse] {self.agent_id} registered as synapse: {self._synapse_id}")
        except (TypeError, ValueError, AttributeError):
            pass  # SynapseRegistry optional - graceful degradation
        self.running = True
        _log.info(f"[*] {self.agent_id} [{self.instance_id}] is AWAKE.")

        last_hb = 0
        try:
            while not self._stop_event.is_set():
                if time.time() - last_hb >= self.heartbeat_interval:
                    registry.heartbeat(self.instance_id, {"load": self.current_load})
                    last_hb = time.time()
                self._poll_mcp()
                time.sleep(self.poll_interval)
        except KeyboardInterrupt:
            pass
        finally:
            registry.deregister(self.instance_id)
            if self._synapse_id:
                try:
                    from synapse_registry import get_synapse_registry

                    get_synapse_registry().deregister(self._synapse_id)
                except (TypeError, ValueError, AttributeError) as e:
                    _log.error("%s: %s", type(e).__name__, e)
                    pass


if __name__ == "__main__":
    pass
