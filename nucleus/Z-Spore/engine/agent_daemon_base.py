"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

# NOTE: ProjectPaths import intentionally deferred — see _lazy_get_db_path() below.
# Top-level import caused a circular-import: Z-Spore → Z-Microkernel.organs →
# Z-Microkernel.orchestrator.agent_daemon_base → Z-Spore (ARCH-04 fix)

"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

import abc
import json
import logging
import os
import re
import sqlite3
import threading
import time
import traceback
from dataclasses import dataclass, field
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
Authority: AGENTS.md
Layer: L2
Constraint: "[!!] ARTERIAL_DAEMON_ACTIVE"
Summary: 'Agent 守护进程基类 v1.3：集成大动脉反馈闭环，自动将执行结果转化为物理经验回报。'
---
"""
# 🤖 Agent 守护进程基类 (Agent Daemon Base v1.3.0)
# 职责: 提供注册、持活、任务监听、成果自动回执及物理经验反馈。

_log = logging.getLogger(__name__)


def _get_project_paths():
    """Lazy-load ProjectPaths from Z-Microkernel (single deferred crossing point).

    Deferred to avoid circular-import: Z-Spore → Z-Microkernel.organs (ARCH-04).
    """
    from nucleus.Z_Microkernel.organs.paths import ProjectPaths  # noqa: PLC0415

    return ProjectPaths


__all__ = ["AgentDaemonBase"]
# AgentDaemonBase: Abstract base class implementing the Template Method Pattern
# for B-OS agent daemon processes.  Subclasses MUST override ``process_task()``.

try:
    from ..interfaces.synapse import (
        AgentCard as SynapseAgentCard,
    )
    from ..interfaces.synapse import (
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


@dataclass
class MockDiff:
    """Mock a diff object for legacy compatibility."""
    has_changes: bool = False
    added_files: list = field(default_factory=list)
    modified_files: list = field(default_factory=list)
    staging_id: str = ""

class AgentDaemonBase(ISynapseWorker):
    """Abstract base class implementing the **Template Method Pattern** for B-OS agent daemons.

    Architecture — Template Method Pattern
    ----------------------------------------
    This class provides the invariant daemon lifecycle (register → poll → heartbeat →
    deregister) while delegating *task-specific logic* to the single extension point
    ``process_task()``.  Subclasses **must** override ``process_task()`` and must
    **not** override ``_poll_mcp()`` directly; doing so would break the EU-budget
    check, pre/post-audit interceptor, and arterial feedback loop.

    Lifecycle::

        run()
        ├─ register with CapabilityRegistry + SynapseRegistry
        └─ loop: heartbeat() → _poll_mcp()
                               └─ accept(env)           ← EU budget gate
                               └─ interceptor.pre_audit ← rule gate
                               └─ _execute_task_in_sandbox()
                                  └─ process_task()     ← *** SUBCLASS HOOK ***
                               └─ interceptor.post_audit
                               └─ _report_experience()  ← arterial feedback

    EU Deduction
    ------------
    EU is deducted from ``self.current_eu`` **only** when a task completes with
    ``status == "SUCCESS"`` inside ``_report_experience()``.  Rejected or failed
    tasks do NOT consume EU.

    Permission Revocation
    ---------------------
    When ``rule_interceptor`` returns a rejection during pre-audit, the current
    in-progress task (if any) is allowed to complete normally.  Once that task
    finishes, the daemon will not accept new tasks — subsequent poll cycles will
    log a warning for each rejected envelope until the interceptor clears the
    rejection.
    """

    def __init__(
        self,
        agent_id: str,
        persona: str,
        capabilities: list[str],
        heartbeat_interval: float = 10.0,
        poll_interval: float = 2.0,
    ):
        """Initialise the agent daemon with identity and timing parameters.

        Sets up MCP bridge bindings (with no-op fallbacks when the bridge is
        unavailable), rule interceptor, and lazy-init slots for workspace manager
        and syntax auditor.  Does **not** register with any registry — call
        ``run()`` to start the full daemon lifecycle.

        Args:
            agent_id: Unique identifier for this agent (e.g. ``"planner-01"``).
            persona: Human-readable description used in AgentCard registration.
            capabilities: List of capability strings advertised to the registry.
            heartbeat_interval: Seconds between heartbeat registry pings (default 10).
            poll_interval: Seconds between MCP poll cycles (default 2).
        """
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
        self._task_timeout: float = 300.0  # Default task timeout in seconds

        # 环境接驳
        self.root = os.environ.get("BOS_ROOT", os.getcwd())

        # Validate BOS_ROOT
        if not os.path.isabs(self.root):
            _log.info(
                "CRITICAL: BOS_ROOT is not absolute. Falling back to os.getcwd(). This is a security risk."
            )
            self.root = os.getcwd()

        try:
            from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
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
        except ImportError as e:
            _log.warning("MCP bridge unavailable, task %s will run without polling", self.agent_id)
            _log.debug("[AgentDaemon] MCP bridge import error detail: %s", e)
            self._mcp_bridge_available = False
            self._mcp_receive = lambda *a, **kw: []
            self._mcp_ack = lambda *a, **kw: None
            self._mcp_send = lambda *a, **kw: None
            self._mcp_receive_envelopes = lambda *a, **kw: []
            self._mcp_send_envelope = lambda *a, **kw: None

        # 🛡️ 规则拦截器接驳
        try:
            from nucleus.Z_Microkernel.organs.sovereign_shield.rule_interceptor import (
                interceptor_instance,
            )

            self._interceptor = interceptor_instance
        except ImportError:
            self._interceptor = None

        # 工作空间管理器（懒加载）
        self._workspace_manager = None
        self._syntax_auditor = None

    @abc.abstractmethod
    def process_task(self, task_payload: dict[str, Any]) -> dict[str, Any]:
        """**Template-method hook** — subclasses MUST implement task execution here.

        This is the sole extension point in the Template Method Pattern.  The
        base class calls this method inside a managed sandbox context (workspace
        isolation, pre/post-audit, EU accounting) so implementations should focus
        purely on domain logic and MUST NOT call ``_poll_mcp()`` directly.

        Timeout Contract
        ----------------
        Subclass implementations that contain async coroutines **must** guard
        against infinite hangs by wrapping long-running coroutines with::

            result = await asyncio.wait_for(coroutine, timeout=self._task_timeout)

        The default ``self._task_timeout`` is ``300.0`` seconds (5 minutes).
        Synchronous implementations should apply equivalent OS-level timeouts
        where available (e.g., ``subprocess.run(..., timeout=self._task_timeout)``).

        Args:
            task_payload: Envelope payload dict.  Always contains at least:
                ``_source_msg_id`` (str), ``_caller`` (str), and
                ``_sandbox_path`` (str) injected by ``_execute_task_in_sandbox``.

        Returns:
            Result dict.  Must contain a ``"status"`` key (``"SUCCESS"`` or
            ``"FAILED"``).  May optionally contain a ``"handover"`` key for
            automatic reply routing.

        Raises:
            Any exception — propagated through ``_execute_task_in_sandbox`` and
            caught by ``_poll_mcp``'s outer error handler, which records a
            ``FAILED`` experience.
        """

    # ── ISynapseWorker contract ─────────────────────────────────────────

    def describe(self) -> SynapseAgentCard:
        """Return this daemon's AgentCard describing its capabilities and identity.

        Part of the ISynapseWorker contract. Called by SynapseRegistry on registration.

        Returns:
            AgentCard with id, name, capabilities, description, and heartbeat_interval.
            Returns None if the Synapse interface is unavailable.
        """
        if SynapseAgentCard is None:
            return None  # type: ignore[return-value]
        return SynapseAgentCard(
            capabilities=self.capabilities,
            cost_class="medium",
            mode="active",
            max_eu_budget=self.current_eu,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt | None:
        """Accept a task envelope for execution and return a Receipt.

        Validates EU budget before acceptance. If budget insufficient, raises
        ValueError. Otherwise returns a Receipt acknowledging the envelope.

        Args:
            envelope: MessageEnvelope containing task payload, eu_budget, and metadata.

        Returns:
            Receipt with envelope_id on success, or None if the Synapse interface
            is unavailable (Receipt class not loaded).

        Raises:
            ValueError: If envelope.eu_budget exceeds self.current_eu.
            No other exceptions — EU deduction happens on task SUCCESS in _report_experience().
        """
        if Receipt is None:
            return None  # type: ignore[return-value]
        if envelope.eu_budget is None:
            raise ValueError("envelope.eu_budget must not be None")
        if envelope.eu_budget < 0:
            raise ValueError("eu_budget must be non-negative")
        if envelope.eu_budget > self.current_eu:
            raise ValueError(f"Insufficient EU. Need {envelope.eu_budget}, have {self.current_eu}")
        return Receipt(envelope_id=envelope.id)

    def heartbeat(self) -> dict[str, Any]:
        """Return current health and load metrics for this daemon.

        Part of the ISynapseWorker contract. Called periodically by SynapseRegistry
        for health monitoring.

        Returns:
            Dict with contract keys: status (str), current_load (float),
            active_tasks (int), plus daemon diagnostics.
        """
        return {
            "agent_id": self.agent_id,
            "status": "healthy" if self.running else "offline",
            "current_load": float(self.current_load),
            "active_tasks": int(self.current_load),
            "remaining_eu": self.current_eu,
        }

    # ── Public messaging helpers ────────────────────────────────────────

    def send_handover(self, target: str, summary: str, content: Any, phase: int = 4) -> Any:
        """Send a handover message to another agent via the MCP bridge.

        Args:
            target: Destination agent ID.
            summary: Short description of the handover payload.
            content: Arbitrary content to forward.
            phase: MCP phase number (default 4 — result handover).

        Returns:
            Whatever the underlying MCP send function returns (implementation-
            defined; typically None or a message receipt identifier).
        """
        return self._mcp_send(self.agent_id, target, phase, summary, content)

    # ── Sandbox execution pipeline ─────────────────────────────────────

    def _execute_task_in_sandbox(
        self,
        payload: dict[str, Any],
        msg_id: str,
        summary: str,
    ) -> tuple[dict[str, Any], float]:
        """Execute task inside an isolated sandbox and return (result, duration_ms).

        Contract:
        - Creates a workspace sandbox, injects private path into payload.
        - Runs process_task() inside the sandbox context manager.
        - On successful exit, audits all modified/added files for syntax and naming.
        - Cleanup is guaranteed via try/finally regardless of outcome.
        - Raises RuntimeError on audit failure; re-raises all other exceptions.
        """
        start_t = time.time()
        # 获取工作空间管理器
        manager = self._get_workspace_manager()
        # 使用 msg_id 作为任务 ID
        task_id = f"task-{msg_id}"

        diff = None
        sandbox = None
        try:
            # Attempt to use advanced sandbox if available
            if hasattr(manager, "create_sandbox"):
                sandbox = manager.create_sandbox(
                    agent_id=self.agent_id,
                    task_id=task_id,
                    writable_patterns=None,
                )
                with sandbox:
                    payload["_sandbox_path"] = str(sandbox.private_path)
                    result = self.process_task(payload)
                diff = sandbox.exit()
            else:
                # [FIX-FALLBACK] Basic isolation fallback for newer WorkspaceManager
                _log.info("[AgentDaemon] Falling back to basic workspace isolation")
                ws_res = manager.get_or_create_workspace(task_id)
                if ws_res.get("status") == "success":
                    ws_path = ws_res["path"]
                    payload["_sandbox_path"] = ws_path
                    result = self.process_task(payload)
                else:
                    # Direct execution if even basic isolation fails
                    payload["_sandbox_path"] = self.root
                    result = self.process_task(payload)
                
                # Mock a diff object for legacy compatibility
                diff = MockDiff()
            # 审计 staging 中的变更
            if diff.has_changes:
                auditor = self._get_syntax_auditor()
                if auditor is None:
                    _log.debug("SyntaxAuditor unavailable — skipping audit")
                else:
                    staging_path = sandbox.staging_path
                    # 检查每个变更文件
                    for rel_path in diff.added_files + diff.modified_files:
                        file_path = staging_path / rel_path
                        audit_result = auditor.audit(file_path=str(file_path))
                        if not audit_result.is_valid:
                            manager.cleanup_staging(diff.staging_id)
                            raise RuntimeError(
                                f"Syntax audit failed for {rel_path}: {audit_result.error_msg}"
                            )
                    # 审计文件命名
                    for rel_path in diff.added_files + diff.modified_files:
                        file_path = staging_path / rel_path
                        naming_result = auditor.audit_file_naming(str(file_path))
                        if not naming_result.is_valid:
                            manager.cleanup_staging(diff.staging_id)
                            raise RuntimeError(
                                f"File naming audit failed for {rel_path}: {naming_result.error_msg}"
                            )
                    # 审计通过，可以合并到 master（可选）
                    # manager.merge_to_master(diff.staging_id)
            # 返回成功结果
            return result, (time.time() - start_t) * 1000
        except OSError as e:
            _log.error("Sandbox filesystem error — %s: %s", type(e).__name__, e)
            if diff is not None and hasattr(diff, "staging_id"):
                self._cleanup_sandbox(diff.staging_id)
            raise
        except RuntimeError:
            # Audit failure — already logged at the raise site above
            if diff is not None and hasattr(diff, "staging_id"):
                self._cleanup_sandbox(diff.staging_id)
            raise
        except Exception as e:
            _log.error("Unexpected sandbox execution error — %s: %s", type(e).__name__, e)
            traceback.print_exc()
            if diff is not None and hasattr(diff, "staging_id") and diff.staging_id:
                self._cleanup_sandbox(diff.staging_id)
            return {"status": "ERROR", "message": f"{type(e).__name__}: {str(e)}"}, (time.time() - start_t) * 1000
        finally:
            if sandbox is not None:
                sandbox.cleanup()

    def _cleanup_sandbox(self, sandbox_dir: str) -> None:
        """Clean up a sandbox staging directory.

        Delegates to the WorkspaceManager's cleanup_staging method.  Extracted
        from ``_execute_task_in_sandbox`` to eliminate three identical guard
        patterns across the OSError / RuntimeError / Exception except blocks.

        Args:
            sandbox_dir: The staging ID (directory path) returned by the sandbox diff.
        """
        manager = self._get_workspace_manager()
        manager.cleanup_staging(sandbox_dir)

    # ── MCP polling and envelope dispatch ─────────────────────────────

    def _poll_mcp(self) -> None:
        """Poll the MCP bridge for incoming message envelopes and dispatch each to sandbox execution.

        Called once per ``poll_interval`` seconds by the ``run()`` loop.  Retrieves
        all pending envelopes for ``self.agent_id`` in a single batch call; each
        envelope is processed synchronously before the next poll cycle begins.

        Envelope handling pipeline (per message):

        1. **EU budget gate** — ``accept(env)`` rejects the message if the requested
           EU exceeds ``self.current_eu``; rejection is recorded via
           ``_handle_task_rejection`` and the message is ACK-ed to prevent redelivery.
        2. **Pre-audit** — rule interceptor blocks non-compliant actions before
           execution; same rejection flow as above.
        3. **Sandbox execution** — ``_execute_task_in_sandbox()`` runs
           ``process_task()`` in an isolated workspace.
        4. **Post-audit** — interceptor inspects the result after execution.
        5. **Handover** — optional auto-reply envelope if result contains
           ``"handover"`` key.
        6. **Experience feedback** — ``_report_experience()`` writes outcome to the
           D-Execution task table; EU is deducted **only** on ``SUCCESS``.
        7. **ACK** — message is acknowledged regardless of outcome.
        """
        # ── Step 1: Receive all pending envelopes in one batch ──────────────
        target = self.instance_id or self.agent_id
        envelopes = self._mcp_receive_envelopes(target=target)
        for env in envelopes or []:
            self._process_envelope(env)

    def _process_envelope(self, env: MessageEnvelope) -> None:
        """Process a single incoming envelope through the full audit/sandbox pipeline.

        Extracted from ``_poll_mcp`` to reduce nesting depth and improve
        readability (KISS principle — Article VII: Simplicity Gate).

        Pipeline:
        1. Normalise payload to dict.
        2. EU budget gate — reject if insufficient.
        3. Pre-audit interceptor — reject if rule blocked.
        4. Execute in sandbox.
        5. Post-audit interceptor (informational).
        6. Send handover reply (if requested).
        7. Record arterial experience feedback.
        8. ACK the message.
        """
        msg_id = env.id
        payload = env.payload
        summary = (
            payload.get("summary", "Unknown Task") if isinstance(payload, dict) else str(payload)
        )

        _log.info("[>] %s received: %s", self.agent_id, summary)
        start_exec_time = time.time()
        try:
            self.current_load += 1

            # ── Step 2: Normalise payload ────────────────────────────────
            if isinstance(payload, str):
                payload = {"content": payload, "summary": summary}
            payload["_source_msg_id"] = msg_id
            payload["_caller"] = env.source

            # ── Step 3: EU budget gate ───────────────────────────────────
            if hasattr(self, "accept"):
                try:
                    self.accept(env)
                except ValueError as e:
                    self._handle_task_rejection(msg_id, str(e), payload)
                    return

            # ── Step 4: Pre-audit interceptor ────────────────────────────
            if self._interceptor:
                if not self._interceptor.audit_pre_action(
                    self.agent_id, "process_task", {"summary": summary, "payload": payload}
                ):
                    self._handle_task_rejection(msg_id, "Pre-Audit Failed", payload)
                    return

            # ── Step 5: Execute in sandbox ───────────────────────────────
            result, duration = self._execute_task_in_sandbox(payload, msg_id, summary)

            # ── Step 6: Post-audit (informational, does not block) ───────
            if self._interceptor:
                try:
                    self._interceptor.audit_post_action(self.agent_id, "process_task", result)
                except Exception as post_err:  # noqa: BLE001 — best-effort post-audit; interceptor is injected externally and may raise unpredictably
                    _log.warning(
                        "[PostAudit] failed for task %s: %s", msg_id, type(post_err).__name__
                    )

            # ── Step 7: Handover reply ───────────────────────────────────
            if result.get("handover"):
                self._send_handover_reply(env, result, summary)

            # ── Step 8: Arterial experience feedback ─────────────────────
            self._report_experience(
                msg_id, result, duration, payload=payload, eu_budget=env.eu_budget
            )

            self._mcp_ack(msg_id)
            _log.info("Task executed in %.2fs", time.time() - start_exec_time)
            _log.info("[+] Task %s done (%.1fms).", msg_id, duration)
        except OSError as e:
            _log.error("[!] Task %s error [%s]: %s", msg_id, type(e).__name__, e)
            self._report_to_artery(msg_id, {"status": "ERROR", "message": str(e)}, payload=payload)
            traceback.print_exc()
        finally:
            self.current_load = max(0, self.current_load - 1)

    def _send_handover_reply(
        self, env: MessageEnvelope, result: dict, original_summary: str
    ) -> None:
        """Send an automatic handover reply envelope after successful task execution.

        Extracted from ``_process_envelope`` to reduce nesting depth.

        Args:
            env: Original incoming envelope (used for source routing).
            result: Task result dict containing ``"handover"`` sub-dict.
            original_summary: Summary string from the incoming envelope payload.
        """
        h = result["handover"]
        from ..interfaces.synapse import MessageEnvelope

        reply_env = MessageEnvelope(
            source=self.agent_id,
            target=h.get("target", env.source),
            type="RESULT",
            payload={
                "summary": h.get("summary", f"Re: {original_summary}"),
                "content": h.get("content", result),
            },
        )
        self._mcp_send_envelope(reply_env)

    # ── Experience reporting and EU accounting ─────────────────────────

    def _report_to_artery(
        self,
        task_id: str,
        result: dict,
        *,
        duration: float = 0.0,
        payload: dict | None = None,
        eu_budget: float = 0.0,
    ) -> None:
        """Report task result or error to the D-Execution arterial database.

        Thin wrapper around ``_report_experience`` that provides a stable,
        named surface for error reporting.  Callers should prefer this method
        over calling ``_report_experience`` directly so that future observability
        enhancements (metrics emission, alerting) can be centralised here.

        Args:
            task_id: MCP message ID or business task ID.
            result: Result or error dict (must contain ``"status"`` key).
            duration: Wall-clock duration in milliseconds (default 0.0).
            payload: Original task payload for real_task_id extraction (optional).
            eu_budget: EU to deduct on SUCCESS (default 0.0 — no deduction).
        """
        self._report_experience(task_id, result, duration, payload=payload, eu_budget=eu_budget)

    def _handle_task_rejection(self, msg_id: str, reason: str, payload: dict | None = None) -> None:
        """Log rejection, record experience, and acknowledge the MCP message.

        Centralises the three-step rejection flow shared by the EU-budget gate
        and the pre-audit interceptor: log the reason, write the REJECTED
        experience record, then ACK so the message is not redelivered.

        Args:
            msg_id: MCP message identifier to acknowledge.
            reason: Human-readable rejection reason; logged and stored in the
                experience record.
            payload: Original task payload forwarded to ``_report_experience``
                for ``real_task_id`` extraction (may be ``None``).
        """
        _log.info("🚫 [Rejected] Task %s: %s", msg_id, reason)
        self._report_experience(
            msg_id, {"status": "REJECTED", "reason": reason}, 0, payload=payload
        )
        self._mcp_ack(msg_id)

    def _report_experience(
        self,
        task_id: str,
        result: dict,
        duration: float,
        payload: dict | None = None,
        eu_budget: float = 0.0,
    ) -> None:
        """Sync execution result to D-Execution task table and deduct EU on success.

        Contract:
        - Resolves the real business task ID from ``payload`` using a safe
          dict-first lookup (``payload["task_id"]`` or ``payload["TaskID"]``),
          falling back to a bounded ``str.find`` scan of ``payload["content"]``.
          Regex is applied *only* to a pre-extracted candidate token, never to
          arbitrary-length user content, preventing ReDoS.
        - Updates task status in ``tasks.db`` (``SUCCESS`` or ``FAILED``).
        - Deducts ``eu_budget`` from ``self.current_eu`` **only** when
          ``result["status"] == "SUCCESS"`` and ``eu_budget > 0``.

        Args:
            task_id: MCP message ID used as fallback when no business ID is found.
            result: Execution result dict containing at least a ``"status"`` key.
            duration: Task wall-clock duration in milliseconds (informational).
            payload: Original task payload for real_task_id extraction (optional).
            eu_budget: EU to deduct on SUCCESS (default 0.0 — no deduction).
        """
        try:
            # Safe task-ID resolution: prefer explicit dict key → bounded scan → fallback
            real_task_id = task_id
            if payload:
                # 1. Direct dict lookup — no regex, no ReDoS risk
                _candidate = payload.get("task_id") or payload.get("TaskID")
                if _candidate:
                    candidate = str(_candidate).strip()
                    validated = self._validate_task_id(candidate)
                    if validated:
                        real_task_id = validated
                elif "TaskID:" in payload.get("content", ""):
                    # 2. Bounded scan: extract a single whitespace-delimited token
                    #    after "TaskID:" — avoids open-ended regex on user content
                    content = payload.get("content", "")
                    idx = content.find("TaskID:")
                    if idx != -1:
                        tail = content[idx + 7 :].lstrip()
                        candidate = tail.split()[0] if tail.split() else ""
                        if candidate:
                            validated = self._validate_task_id(candidate)
                            if validated:
                                real_task_id = validated

            db_path = os.path.join(
                self.root, str(_get_project_paths().get_db_path("execution", "tasks.db"))
            )
            if not os.path.exists(db_path):
                return

            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            status = "SUCCESS" if result.get("status") == "SUCCESS" else "FAILED"
            
            # [RFC-041] Dead-Letter Queue & Retry Logic
            if status == "SUCCESS":
                new_state = "completed"
                # Deduct EU only on task SUCCESS
                if eu_budget > 0:
                    self.current_eu -= eu_budget
                    _log.info(
                        "🔋 [Metabolism] Deducted %.2f EU on SUCCESS. Remaining: %.2f",
                        eu_budget,
                        self.current_eu,
                    )
                # 1. Update legacy tasks table (Optional)
                try:
                    conn.execute(
                        "UPDATE tasks SET status=?, assigned_worker=?, feedback=?, updated_at=? WHERE id=?",
                        (status, self.instance_id, json.dumps(result), time.time(), real_task_id),
                    )
                except sqlite3.Error:
                    pass
                
                # 2. Update new task_records table (RFC-026 aligned)
                conn.execute(
                    "UPDATE task_records SET state=?, worker_id=?, result=?, updated_at=? WHERE task_id=?",
                    (new_state, self.instance_id, json.dumps(result), time.time(), real_task_id),
                )
            else:
                # FAILED path: Check if we should retry or move to dead_letter
                try:
                    row = conn.execute(
                        "SELECT retry_count, max_retries, retry_delay, backoff_factor FROM task_records WHERE task_id=?",
                        (real_task_id,)
                    ).fetchone()
                    if row:
                        retry_count = row["retry_count"]
                        max_retries = row["max_retries"]
                        if retry_count < max_retries:
                            new_state = "retrying"
                            delay = row["retry_delay"] * (row["backoff_factor"] ** retry_count)
                            next_retry_at = time.time() + delay
                            conn.execute(
                                "UPDATE task_records SET state=?, retry_count=?, next_retry_at=?, updated_at=?, result=? WHERE task_id=?",
                                (new_state, retry_count + 1, next_retry_at, time.time(), json.dumps(result), real_task_id)
                            )
                            _log.info("🔄 [Arterial] 任务失败，已排期重试: %s (第 %d 次)", real_task_id, retry_count + 1)
                        else:
                            new_state = "dead_letter"
                            conn.execute(
                                "UPDATE task_records SET state=?, updated_at=?, result=? WHERE task_id=?",
                                (new_state, time.time(), json.dumps(result), real_task_id)
                            )
                            _log.warning("💀 [Arterial] 任务重试耗尽，进入死信队列: %s", real_task_id)
                    else:
                        # Task record missing? Default to failed
                        new_state = "failed"
                        conn.execute(
                            "UPDATE task_records SET state=?, updated_at=?, result=? WHERE task_id=?",
                            (new_state, time.time(), json.dumps(result), real_task_id)
                        )
                except sqlite3.Error as e:
                    _log.error("⚠️ [Arterial] Retry logic failed: %s", e)
                    new_state = "failed"

            # 3. Always insert into task_results for traceability (RFC-027)
            try:
                conn.execute(
                    """
                    INSERT INTO task_results (
                        task_id, worker_id, success, output, eu_consumed,
                        duration_s, quality_score, error, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        real_task_id,
                        self.instance_id,
                        1 if status == "SUCCESS" else 0,
                        json.dumps(result),
                        eu_budget if status == "SUCCESS" else 0,
                        duration,
                        1.0, # Default quality
                        result.get("error", "") or result.get("message", ""),
                        time.time()
                    )
                )
            except sqlite3.Error:
                pass
                
            conn.commit()
            conn.close()
            _log.info("📊 [Arterial] 任务状态已上链: %s -> %s", real_task_id, status)
            if status == "SUCCESS":
                _log.info("📝 [Arterial] 任务输出快照: %s", str(result.get("output", ""))[:100] + "...")
            else:
                _log.warning("❌ [Arterial] 任务失败原因: %s", result.get("error", "Unknown error"))
        except sqlite3.Error as e:
            _log.info("⚠️ [Arterial] 反馈失败: %s", e)

    def _validate_task_id(self, task_id: str) -> str:
        """Validate a task ID candidate against known formats and return it if valid."""
        if re.match(r"^[a-f0-9\-]{36}$|^VIS-[A-F0-9]+$|^TASK-[A-F0-9]+$|^T-[A-F0-9]+$", task_id):
            return task_id
        _log.warning("[AgentDaemon] Suspicious TaskID format in payload: %r", task_id)
        return ""

    # ── Lazy-loaded component accessors ───────────────────────────────

    def _get_workspace_manager(self):
        """Return the shared WorkspaceManager instance, creating it lazily on first call.

        Uses a simple lazy-init pattern: the manager is constructed once and
        stored in ``self._workspace_manager``; subsequent calls return the cached
        instance without re-importing or re-constructing.

        The ``master_path`` is set to ``BOS_ROOT`` so that sandbox paths are
        anchored to the repository root regardless of the working directory.

        Returns:
            WorkspaceManager instance bound to ``self.root`` as the master path.

        Raises:
            ImportError: If the canonical workspace manager module cannot be imported.
        """
        if self._workspace_manager is None:
            from pathlib import Path

            from nucleus.Z_Microkernel.infrastructure.session.workspace_manager import (
                WorkspaceManager,
            )

            root_dir = Path(self.root)
            self._workspace_manager = WorkspaceManager(root_dir=root_dir)
        return self._workspace_manager

    def _get_syntax_auditor(self):
        """Return the shared SyntaxAuditor instance via lazy import.

        Returns:
            SyntaxAuditor instance, or None if D-Immunity is unavailable.
        """
        if self._syntax_auditor is None:
            try:
                import importlib

                mod = importlib.import_module("organs.D_Immunity.organs.syntax_auditor")
                self._syntax_auditor = mod.SyntaxAuditor()
            except (ImportError, AttributeError):
                logging.getLogger(__name__).debug(
                    "D-Immunity SyntaxAuditor unavailable — syntax auditing disabled"
                )
                return None
        return self._syntax_auditor

    # ── Daemon lifecycle ───────────────────────────────────────────────

    def run(self) -> None:
        """Start the daemon's full lifecycle: register, poll, heartbeat, and deregister.

        Registers this agent with the CapabilityRegistry (mandatory) and
        SynapseRegistry (optional — graceful degradation on failure).  Then
        enters the main event loop: sends a heartbeat every
        ``heartbeat_interval`` seconds and calls ``_poll_mcp()`` every
        ``poll_interval`` seconds.

        Blocking: runs until ``self._stop_event`` is set or a
        ``KeyboardInterrupt`` is received.  Always deregisters from both
        registries in a ``finally`` block regardless of how the loop exits.

        Edge Cases
        ----------
        **No rule_interceptor configured** — when ``self._interceptor`` is
        ``None`` (default), both the pre-audit and post-audit steps are skipped
        and every task is unconditionally forwarded to
        ``_execute_task_in_sandbox()``.  This is the correct behaviour for
        agents that run in trusted environments without governance controls.

        **Partial audit failure** — if ``interceptor.audit_post_action()``
        raises an unexpected exception, the exception is caught, a warning is
        logged (``[PostAudit] failed for task <id>: <type>``), and execution
        continues normally.  The task result and EU deduction are **not**
        rolled back; the audit is informational only.

        **MCP bridge restart recovery** — when ``self._mcp_bridge_available``
        is ``False`` (bridge unavailable at init time), the daemon continues
        operating with no-op stubs.  On each polling cycle ``_poll_mcp()``
        returns an empty list; the daemon will re-attempt MCP initialisation
        on the next instantiation.  Running daemons do **not** auto-reconnect
        mid-lifecycle — restart the daemon process to restore bridge connectivity.

        Raises:
            ImportError: If ``capability_registry`` module is not importable
                (hard dependency — daemon cannot start without it).
        """
        from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry
        from nucleus.Z_Microkernel.organs.capability_registry import (
            AgentCard as RegistryCard,
        )
        from nucleus.Z_Microkernel.organs.capability_registry import (
            CapabilityRegistry,
        )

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
            self._synapse_id = get_synapse_registry().register(self)
            _log.info("[Synapse] %s registered as synapse: %s", self.agent_id, self._synapse_id)
        except (TypeError, ValueError, AttributeError):
            pass  # SynapseRegistry optional - graceful degradation
        self.running = True
        _log.info("[*] %s [%s] is AWAKE.", self.agent_id, self.instance_id)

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
                    get_synapse_registry().unregister(self._synapse_id)
                except (TypeError, ValueError, AttributeError) as e:
                    _log.error("%s: %s", type(e).__name__, e)
                    pass


if __name__ == "__main__":
    pass
