"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import json
import logging
import os
import shlex
import signal
import subprocess
import threading
import time
import uuid
from collections.abc import Callable
from pathlib import Path
from threading import RLock
from typing import Any

from nucleus.interfaces.swarm import TaskResult, WorkerHandle, WorkerState
from nucleus.interfaces.worker_context import generate_possession_prompt
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.engine.retry_policy import (
    RetryExhaustedError,
    RetryPolicy,
    RetryState,
)
from organs.D_Execution.organs.engine.task_store import TaskState, TaskStore

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Engine_Component ≡ Swarm_Hatcher
# 内涵 ≝ {Spawn, Inject, Timeout, Return}
# 外延 ≝ {h | h ∈ D-Execution ∧ spawns(h, Workers)}
# 功能 ⊢ {SpawnSubprocess, InjectEnv, EnforceTimeout, ReturnHandle}
# =============================================================================

"""
---
Type: Engine Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L3
Constraint: "[!!] MUST RESIDE IN D-Execution/organs/engine/ (ImmunityGuard authorized path).
  MUST USE SUBPROCESS.POPEN SECURELY. MUST INJECT ONLY WHITELISTED ENV VARS."
Summary: 'Hatcher — On-demand Swarm Worker spawner. Converts a spore template +
  task prompt into a live subprocess WorkerHandle.'
Tags:
- hatcher
- swarm
- subprocess
- worker
---
"""

_log = logging.getLogger(__name__)

# ─── _project_root resolution (for path construction — no sys.path mutation) ──
try:
    _project_root = os.environ.get("BOS_ROOT")
    if not _project_root:
        _current = os.path.dirname(os.path.abspath(__file__))
        while _current != "/":
            if os.path.exists(os.path.join(_current, "nucleus")) and os.path.exists(
                os.path.join(_current, "organs")
            ):
                _project_root = _current
                break
            _current = os.path.dirname(_current)
except OSError:
    _project_root = None

_log = logging.getLogger(__name__)

logger = logging.getLogger(__name__)


def _emit_hatcher_event(event_type: str, payload: dict) -> None:
    """Emit a best-effort EventBus event from Hatcher — never raises."""
    try:
        import importlib as _il  # noqa: PLC0415

        _eb = _il.import_module("organs.D_Execution.organs.engine.event_bus")
        _eb.EventBus.get_instance().publish(_eb.make_event(event_type, "hatcher", payload))
    except (ImportError, ModuleNotFoundError, RuntimeError):  # noqa: BLE001
        pass


# ─── Constants ────────────────────────────────────────────────────────────────

_DEFAULT_HATCH_TIMEOUT_S: float = 30.0
_PROCESS_POLL_INTERVAL_S: float = 0.25  # How often to check if process started

# ─── Internal-thread executor registry ───────────────────────────────────────
# Maps spore_id (or prefix) → callable(task_prompt, soul_context) → (output, quality)
_INTERNAL_THREAD_EXECUTORS: dict[str, Callable[[str, dict | None], tuple[str, float]]] = {}


def register_internal_executor(spore_prefix: str, executor: Callable) -> None:
    """Register a callable as the executor for internal-thread spores matching *spore_prefix*.

    The executor signature is::

        def executor(task_prompt: str, soul_context: dict | None) -> tuple[str, float]:
            ...  # returns (output_text, quality_score)

    Args:
        spore_prefix: Spore ID (or prefix) to match at execution time.
        executor:     Callable invoked inside the thread with
                      (task_prompt, soul_context).
    """
    _INTERNAL_THREAD_EXECUTORS[spore_prefix] = executor
    logger.debug("[Hatcher] Registered internal executor for spore prefix '%s'.", spore_prefix)


# ─── Module-level thread worker function ─────────────────────────────────────


def _thread_worker(
    worker_id: str,
    spore_id: str,
    task_prompt: str,
    soul_context: dict | None,
    eu_budget: float,
    result_bus: Any,
    cancel_event: threading.Event,
) -> None:
    """Thread target for in-process swarm workers.

    Looks up a registered executor by *spore_id* (full match, then 8-char
    prefix fallback).  Falls back to a deterministic echo task when no
    executor is registered — which is useful for testing and lightweight work.

    Posts a :class:`~nucleus.interfaces.swarm.TaskResult` to *result_bus*
    unconditionally on completion (success or failure).
    """
    import time as _time  # local alias to avoid shadowing module-level name

    start = _time.time()
    orchestration_hint = soul_context.get("orchestration", {}) if isinstance(soul_context, dict) else {}

    def _apply_runtime_metadata(result: TaskResult) -> TaskResult:
        if not isinstance(soul_context, dict):
            return result
        result.control_plane = str(soul_context.get("control_plane", ""))
        result.controller_session_id = str(
            soul_context.get("controller_session_id", soul_context.get("session_id", ""))
        )
        result.controller_node_id = str(
            soul_context.get("controller_node_id", soul_context.get("node_id", ""))
        )
        result.governance_status = str(soul_context.get("governance_status", ""))
        history = soul_context.get("governance_history", [])
        if isinstance(history, list):
            result.governance_history = [
                item for item in history if isinstance(item, dict)
            ]
        if isinstance(orchestration_hint, dict):
            result.orchestration_id = str(orchestration_hint.get("orchestration_id", ""))
            result.orchestration_target = str(orchestration_hint.get("target", ""))
            result.orchestration_goal = str(orchestration_hint.get("goal", ""))
        return result

    # ── Early-out on cancellation ─────────────────────────────────────────
    if cancel_event.is_set():
        result = _apply_runtime_metadata(TaskResult(
            task_id=f"T-{worker_id[:8]}",
            worker_id=worker_id,
            success=False,
            output="",
            eu_consumed=0.0,
            duration_s=0.0,
            quality_score=0.0,
            error="Task cancelled before execution",
        ))
        result_bus.post_result(result)
        return

    try:
        # Executor lookup: full spore_id first, then 8-char prefix, then worker_id prefix
        executor = (
            _INTERNAL_THREAD_EXECUTORS.get(spore_id)
            or _INTERNAL_THREAD_EXECUTORS.get(spore_id[:8])
            or _INTERNAL_THREAD_EXECUTORS.get(worker_id[:8])
        )
        if executor is None:
            # Default: echo task (useful for testing and lightweight work)
            output = f"[internal-thread] Task completed: {task_prompt[:100]}"
            quality = 0.8
        else:
            output, quality = executor(task_prompt, soul_context)

        result = _apply_runtime_metadata(TaskResult(
            task_id=f"T-{worker_id[:8]}",
            worker_id=worker_id,
            success=True,
            output=output,
            eu_consumed=min(0.1, eu_budget),
            duration_s=_time.time() - start,
            quality_score=quality,
            error="",
        ))
    except Exception as exc:  # noqa: BLE001
        result = _apply_runtime_metadata(TaskResult(
            task_id=f"T-{worker_id[:8]}",
            worker_id=worker_id,
            success=False,
            output="",
            eu_consumed=0.0,
            duration_s=_time.time() - start,
            quality_score=0.0,
            error=str(exc),
        ))

    result_bus.post_result(result)


class HatchTimeoutError(TimeoutError):
    """Raised when a worker process does not start within the hatch timeout."""


class HatchError(RuntimeError):
    """Raised when a worker process exits immediately (hatch failure)."""


class Hatcher(BaseMembrane):
    """
    Spawns CLI-based Swarm Workers as secure subprocesses.

    Responsibilities:
    - Parse the ``cli_command_template`` from a spore config.
    - Inject ONLY the env vars listed in ``env_whitelist`` from the current OS env.
    - Launch the process with :class:`subprocess.Popen`.
    - Verify the process is alive within ``hatch_timeout_s``.
    - Return a :class:`WorkerHandle` in ``ACTIVE`` state.

    Security invariant (enforced by membrane_audit_hook):
        This module MUST remain inside ``D-Execution/organs/engine/`` so that the
        audit hook's authorized-path check passes for ``subprocess.Popen`` calls.
    """

    def __init__(self, task_store: TaskStore | None = None) -> None:
        super().__init__(metadata_path="D-Execution/organs/engine/hatcher.py")
        self._lock = RLock()
        # worker_id → WorkerHandle for all hatched workers this instance manages
        self._handles: dict[str, WorkerHandle] = {}
        # Internal-thread tracking (separate from subprocess handles)
        self._threads: dict[str, threading.Thread] = {}
        self._cancel_events: dict[str, threading.Event] = {}
        # Retry state tracking
        self._retry_states: dict[str, RetryState] = {}
        self._retry_policy: RetryPolicy | None = None
        self._task_store: TaskStore | None = task_store
        self.initialize()

    # ─── IOrgan ───────────────────────────────────────────────────────────────

    def initialize(self) -> None:
        super().initialize()
        logger.info("[Hatcher] Initialized.")
        _emit_hatcher_event("hatcher.initialized", {"status": "ready"})

    def shutdown(self) -> None:
        """Terminate all managed workers on shutdown."""
        with self._lock:
            for handle in list(self._handles.values()):
                try:
                    self._terminate_process(handle, reason="Hatcher.shutdown")
                except (TypeError, ValueError, AttributeError) as exc:
                    logger.warning(
                        f"[Hatcher] Shutdown cleanup error for {handle.worker_id}: {exc}"
                    )
        super().shutdown()
        _emit_hatcher_event("hatcher.shutdown", {"status": "terminated"})

    # ─── Public API ───────────────────────────────────────────────────────────

    def hatch(
        self,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict | None = None,
        retry_policy: RetryPolicy | None = None,
    ) -> WorkerHandle:
        """Spawn a new Worker subprocess from a spore template.

        Args:
            spore_config:  Spore dict loaded by SporeRegistry (must have
                           ``cli_command_template`` for ``handler_type=cli_subprocess``).
            task_prompt:   Raw task description injected as the final CLI argument.
            eu_budget:     EU budget ceiling for this worker.
            soul_context:  Optional soul role context dict (from
                           ``PossessionSession.role_context()``).  When provided
                           the following env vars are injected into the subprocess:
                           ``BOS_SOUL_ROLE_ID``, ``BOS_SOUL_PERSONA``,
                           ``BOS_SOUL_CAPABILITIES``, ``BOS_SOUL_CONSTRAINTS``,
                           ``BOS_SOUL_CONTEXT``.
            retry_policy:  Optional retry policy for automatic retries on failure.
                           When provided, failed workers are re-spawned with
                           exponential backoff until ``max_attempts`` is exhausted.

        Returns:
            A :class:`WorkerHandle` with ``state=ACTIVE`` and a live ``.process``.

        Raises:
            HatchTimeoutError: Process did not start within ``hatch_timeout_s``.
            HatchError:        Process exited immediately with non-zero code.
            ValueError:        Unsupported handler_type or missing template.
        """
        spore_id = spore_config.get("id", "unknown")
        handler_type = spore_config.get("handler_type", "cli_subprocess")
        hatch_timeout = float(spore_config.get("hatch_timeout_s", _DEFAULT_HATCH_TIMEOUT_S))
        effective_policy = retry_policy or self._retry_policy

        logger.info(
            f"[Hatcher] Hatching spore='{spore_id}' handler='{handler_type}' eu={eu_budget}"
        )

        try:
            handle = self._dispatch_hatch(
                handler_type, spore_config, task_prompt, eu_budget, hatch_timeout, soul_context
            )
        except (HatchError, HatchTimeoutError) as exc:
            if effective_policy is not None:
                return self._handle_hatch_failure(
                    str(exc), spore_config, task_prompt, eu_budget, soul_context, effective_policy
                )
            raise

        # Store retry context so future failures can be retried
        if effective_policy is not None:
            with self._lock:
                self._retry_states[handle.worker_id] = RetryState(
                    attempt_count=0,
                    last_error="",
                    spore_config=dict(spore_config),
                    task_prompt=task_prompt,
                    eu_budget=eu_budget,
                    soul_context=soul_context,
                )
        return handle

    def _dispatch_hatch(
        self,
        handler_type: str,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        hatch_timeout: float,
        soul_context: dict | None,
    ) -> WorkerHandle:
        """Route to the correct handler-type spawner."""
        if handler_type == "cli_subprocess":
            return self._hatch_cli_subprocess(
                spore_config, task_prompt, eu_budget, hatch_timeout, soul_context=soul_context
            )
        elif handler_type == "internal_thread":
            return self._hatch_internal_thread(
                spore_config, task_prompt, eu_budget, soul_context=soul_context
            )
        elif handler_type == "agent_cli":
            return self._hatch_agent_cli(
                spore_config, task_prompt, eu_budget, soul_context=soul_context
            )
        else:
            spore_id = spore_config.get("id", "unknown")
            raise ValueError(
                f"[Hatcher] Unsupported handler_type='{handler_type}' for spore '{spore_id}'. "
                f"Supported types: 'cli_subprocess', 'internal_thread', 'agent_cli'."
            )

    # ── Async dispatch (AGENT-03/04 extension) ────────────────────────────────

    async def dispatch_task_async(
        self,
        task: dict,
        worker_pool: object | None = None,
    ) -> str:
        """Dispatch *task* through a :class:`WorkerPool` when available.

        Parameters
        ----------
        task:
            Task dict following the WorkerPool task-type convention
            (``{"type": "passthrough"|"llm_generate"|"async_llm_generate", ...}``).
        worker_pool:
            An already-started :class:`WorkerPool` instance.  When ``None``
            the method falls back to local in-process execution.

        Returns
        -------
        str
            ``task_id`` returned by WorkerPool, or ``"local:<result>"`` when
            executed locally.

        Notes
        -----
        This method intentionally does NOT mutate ``self._handles`` — it is a
        pure async dispatch helper and does not interfere with the existing
        ``hatch()`` / ``terminate()`` subprocess lifecycle.
        """
        from organs.D_Execution.organs.engine.worker_pool import WorkerPool  # noqa: PLC0415

        # Prefer caller-supplied pool; otherwise no pool available
        pool: WorkerPool | None = worker_pool if isinstance(worker_pool, WorkerPool) else None

        if pool is not None and pool.is_running:
            task_id = await pool.submit(task)
            logger.debug("[Hatcher] dispatch_task_async → pool task_id=%s", task_id)
            return task_id

        # Fallback: execute locally (synchronous passthrough only)
        return await self._execute_locally(task)

    async def _execute_locally(self, task: dict) -> str:
        """Local fallback execution for dispatch_task_async."""
        import asyncio  # noqa: PLC0415

        task_type = task.get("type", "passthrough")
        if task_type in ("passthrough",):
            payload = task.get("payload", task)
            await asyncio.sleep(0)  # yield
            return f"local:{payload!r}"
        # For other task types fall back to best-available provider (avoids MockProvider)
        try:
            from organs.D_Execution.organs.llm.provider import LLMRequest  # noqa: PLC0415
            from organs.D_Execution.organs.llm.provider_factory import (  # noqa: PLC0415
                get_default_factory,
            )

            if task_type in ("llm_generate", "async_llm_generate"):
                provider = get_default_factory().get_best_available()
                req_data = task.get("request", {})
                request = LLMRequest(prompt=req_data.get("prompt", "local-fallback"))
                response = await provider.async_generate(request)
                return f"local:{response.content}"
        except (ImportError, OSError, ValueError) as e:
            logger.warning("[Hatcher] _execute_locally error: %s", e)
        return f"local:unhandled-task-type={task_type!r}"

    def terminate(self, worker_id: str, reason: str = "explicit_terminate") -> None:
        """Gracefully terminate a managed worker.

        For *cli_subprocess* workers: SIGTERM → 5s grace → SIGKILL.
        For *internal_thread* workers: sets the cancellation Event and joins
        the thread with a 5-second timeout (Python threads cannot be forcibly
        killed, so the timeout is best-effort).

        Args:
            worker_id: ID of the worker to terminate.
            reason:    Human-readable termination reason for logging.

        Raises:
            KeyError: If worker_id is unknown to this Hatcher instance.
        """
        with self._lock:
            handle = self._handles.get(worker_id)
            is_thread = worker_id in self._threads

        if handle is None:
            raise KeyError(f"[Hatcher] Unknown worker_id='{worker_id}'")

        if is_thread:
            self._terminate_thread(worker_id, reason=reason)
        else:
            self._terminate_process(handle, reason=reason)

    # ─── Cancellation & drain ────────────────────────────────────────────────

    def cancel(self, worker_id: str) -> bool:
        """Request cancellation for a managed worker.

        Sets the cancel event (for thread workers), terminates the process (for
        subprocess workers), marks the :class:`WorkerHandle` as ``REAPED``, and
        persists a ``cancelled`` state in the :class:`TaskStore` when available.

        Returns ``True`` if the worker existed and was cancelled, ``False`` if
        the *worker_id* was unknown.
        """
        with self._lock:
            handle = self._handles.get(worker_id)
        if handle is None:
            return False

        # Set cancel event if this is a thread worker
        with self._lock:
            cancel_event = self._cancel_events.get(worker_id)
        if cancel_event is not None:
            cancel_event.set()

        try:
            self.terminate(worker_id, reason="cancel")
        except KeyError:
            pass

        # Persist cancellation in TaskStore
        if self._task_store is not None:
            task_id = f"T-{worker_id[:8]}"
            try:
                self._task_store.transition(task_id, TaskState.cancelled)
            except KeyError:
                pass

        _emit_hatcher_event("hatcher.worker.cancelled", {"worker_id": worker_id})
        return True

    def drain_all(self, timeout: float = 30.0) -> None:
        """Cancel every managed worker and wait for completion.

        Args:
            timeout: Maximum wall-clock seconds to wait for all workers to
                     finish after cancellation signals are sent.
        """
        with self._lock:
            worker_ids = list(self._handles.keys())

        for wid in worker_ids:
            self.cancel(wid)

        deadline = time.monotonic() + timeout
        for wid in worker_ids:
            remaining = max(0.0, deadline - time.monotonic())
            if remaining <= 0:
                break
            with self._lock:
                thread = self._threads.get(wid)
            if thread is not None and thread.is_alive():
                thread.join(timeout=remaining)

        _emit_hatcher_event(
            "hatcher.drain_all",
            {"worker_count": len(worker_ids), "timeout": timeout},
        )
        logger.info("[Hatcher] drain_all complete — %d worker(s) cancelled.", len(worker_ids))

    # ─── Internal helpers ─────────────────────────────────────────────────────

    def _build_command(self, template: str, task_prompt: str) -> list[str]:
        """Parse cli_command_template and inject task_prompt safely.

        The placeholder ``{TASK_PROMPT}`` (optionally wrapped in single/double
        quotes) is replaced with the actual task prompt BEFORE shlex.split so
        that the prompt is passed as a single shell argument.

        This avoids shell=True — the prompt is appended as a discrete list element.
        """
        # Normalise quoted placeholder variants: '{TASK_PROMPT}', "{TASK_PROMPT}", {TASK_PROMPT}
        _SENTINEL = "___TASK_PROMPT_SENTINEL___"
        normalised = (
            template.replace("'{TASK_PROMPT}'", _SENTINEL)
            .replace('"{TASK_PROMPT}"', _SENTINEL)
            .replace("{TASK_PROMPT}", _SENTINEL)
        )
        base_parts = shlex.split(normalised)
        return [task_prompt if part == _SENTINEL else part for part in base_parts]

    def _build_env(self, env_whitelist: list[str]) -> dict[str, str]:
        """Build a minimal environment dict containing only whitelisted keys."""
        filtered: dict[str, str] = {}
        for key in env_whitelist:
            value = os.environ.get(key)
            if value is not None:
                filtered[key] = value
        # Always expose PATH so the CLI binary can be found
        if "PATH" not in filtered and "PATH" in os.environ:
            filtered["PATH"] = os.environ.get("PATH", "/usr/bin:/bin")
        return filtered

    def _hatch_cli_subprocess(
        self,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        hatch_timeout: float,
        soul_context: dict | None = None,
    ) -> WorkerHandle:
        """Core subprocess launch logic for cli_subprocess handler type."""
        template = spore_config.get("cli_command_template", "")
        if not template:
            raise ValueError(
                f"[Hatcher] Spore '{spore_config.get('id')}' is missing 'cli_command_template'."
            )

        cmd = self._build_command(template, task_prompt)
        env_whitelist: list[str] = spore_config.get("env_whitelist", [])
        env = self._build_env(env_whitelist)

        # ── Soul role context injection ───────────────────────────────────────
        if soul_context:
            soul_env: dict[str, str] = {
                "BOS_SOUL_ROLE_ID": str(soul_context.get("role_id", "")),
                "BOS_SOUL_PERSONA": str(soul_context.get("persona", "")),
                "BOS_SOUL_CAPABILITIES": json.dumps(soul_context.get("capabilities", [])),
                "BOS_SOUL_CONSTRAINTS": json.dumps(soul_context.get("constraints", [])),
                "BOS_SOUL_CONTEXT": json.dumps(soul_context),
            }
            env = {**env, **soul_env}
            logger.info(
                f"[Hatcher] Injecting soul context role_id={soul_context.get('role_id')!r} "
                f"into worker env."
            )
        # ── HoloMemory injection ──────────────────────────────────────────────
        try:
            HoloMemoryInjector = __import__(
                "organs.D_Gateway.organs.holo_memory_injector", fromlist=["HoloMemoryInjector"]
            ).HoloMemoryInjector

            role_id = soul_context.get("role_id", "") if soul_context else ""
            task_intent = task_prompt[:200] if task_prompt else ""
            _mem_injector = HoloMemoryInjector()
            _mem_slices = _mem_injector.retrieve_for_role(role_id=role_id, task_intent=task_intent)
            if _mem_slices:
                env["BOS_MEMORY_CONTEXT"] = _mem_injector.serialize_for_env(_mem_slices)
                logger.debug(
                    "[Hatcher] Injected %d memory slice(s) into worker env.", len(_mem_slices)
                )
        except ImportError as _exc:
            logger.debug("[Hatcher] HoloMemory injection skipped (non-fatal): %s", _exc)

        # ── Knowledge graph injection ─────────────────────────────────────────
        try:
            KnowledgeInjector = __import__(
                "organs.D_Gateway.organs.knowledge_injector", fromlist=["KnowledgeInjector"]
            ).KnowledgeInjector

            role_id = soul_context.get("role_id", "") if soul_context else ""
            _know_injector = KnowledgeInjector()
            _know_slices = _know_injector.get_static_knowledge(role_id)
            if _know_slices:
                env["BOS_KNOWLEDGE_CONTEXT"] = _know_injector.serialize_for_env(_know_slices)
                logger.debug(
                    "[Hatcher] Injected %d knowledge slice(s) into worker env.", len(_know_slices)
                )
        except ImportError as _exc:
            logger.debug("[Hatcher] Knowledge injection skipped (non-fatal): %s", _exc)

        capabilities: list[str] = spore_config.get("capabilities", [])
        worker_id = f"worker_{spore_config.get('id', 'unknown')}_{uuid.uuid4().hex[:8]}"
        spore_id = spore_config.get("id", "unknown")

        # ── Standard identity injection ───────────────────────────────────────
        self._inject_identity(
            worker_id=worker_id, spore_config=spore_config, env=env, soul_context=soul_context
        )

        logger.info(f"[Hatcher] Spawning worker={worker_id} cmd={cmd[0]!r} …")

        # ── EU pre-deduction from EnergyLedger (non-blocking; failure is non-fatal) ─
        try:
            import sqlite3  # noqa: PLC0415

            EnergyLedger = __import__(
                "organs.D_Economy.organs.energy_ledger",
                fromlist=["EnergyLedger"],
            ).EnergyLedger
            _ledger = EnergyLedger()
            try:
                _ledger._handle_consume(
                    {
                        "agent_id": worker_id,
                        "amount": eu_budget,
                        "reason": f"swarm_hatch:{spore_id}",
                    },
                )
            finally:
                if hasattr(_ledger, "close"):
                    _ledger.close()
            logger.info(f"[Hatcher] Pre-deducted {eu_budget} EU for worker '{worker_id}'")
        except (
            ImportError,
            KeyError,
            AttributeError,
            OSError,
            RuntimeError,
            ValueError,
            sqlite3.Error,
        ) as exc:
            logger.warning(f"[Hatcher] EU pre-deduction skipped (non-fatal): {exc}")

        # ── Launch process ────────────────────────────────────────────────────
        try:
            process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                # No shell=True — security invariant
            )
        except (FileNotFoundError, PermissionError) as exc:
            logger.error(f"[Hatcher] Failed to spawn '{cmd[0]}': {exc}")
            raise HatchError(
                f"[Hatcher] Could not spawn CLI '{cmd[0]}' for spore "
                f"'{spore_config.get('id')}': {exc}"
            ) from exc

        # ── Hatch timeout: poll until process is confirmed running ─────────────
        deadline = time.monotonic() + hatch_timeout
        while time.monotonic() < deadline:
            rc = process.poll()
            if rc is None:
                # Process still running — hatch succeeded
                break
            # Process exited already
            stdout_bytes = process.stdout.read() if process.stdout else b""
            stderr_bytes = process.stderr.read() if process.stderr else b""
            stdout = stdout_bytes.decode("utf-8", errors="replace")
            stderr = stderr_bytes.decode("utf-8", errors="replace")
            logger.error(
                f"[Hatcher] Worker '{worker_id}' exited immediately rc={rc}. "
                f"stdout={stdout[:200]!r} stderr={stderr[:200]!r}"
            )
            raise HatchError(
                f"[Hatcher] Worker '{worker_id}' exited immediately with rc={rc}. "
                f"stderr: {stderr[:500]}"
            )
            time.sleep(_PROCESS_POLL_INTERVAL_S)
        else:
            # Deadline passed without confirmation
            process.kill()
            logger.error(f"[Hatcher] Worker '{worker_id}' failed to start within {hatch_timeout}s")
            raise HatchTimeoutError(
                f"[Hatcher] Worker '{worker_id}' did not start within {hatch_timeout}s "
                f"(spore='{spore_config.get('id')}')"
            )

        now = time.time()
        handle = WorkerHandle(
            worker_id=worker_id,
            spore_id=spore_config.get("id", "unknown"),
            pid=process.pid,
            state=WorkerState.ACTIVE,
            eu_budget=eu_budget,
            eu_consumed=0.0,
            started_at=now,
            last_heartbeat=now,
            capabilities=capabilities,
            process=process,
        )

        with self._lock:
            self._handles[worker_id] = handle

        logger.info(
            f"[Hatcher] ✅ Worker '{worker_id}' hatched successfully "
            f"(pid={process.pid}, eu_budget={eu_budget})"
        )
        _emit_hatcher_event(
            "hatcher.worker.hatched",
            {"worker_id": worker_id, "pid": process.pid, "handler": "cli_subprocess"},
        )
        return handle

    def _hatch_internal_thread(
        self,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict | None = None,
    ) -> WorkerHandle:
        """Spawn a swarm worker as an in-process daemon thread.

        The thread function:

        1. Accepts *task_prompt* and *soul_context* as inputs.
        2. Calls the registered executor (if any) **or** runs a default echo task.
        3. Posts a :class:`~nucleus.interfaces.swarm.TaskResult` to the
           process-wide :class:`ResultBus` on completion.
        4. Handles exceptions gracefully — posts a failed TaskResult instead of
           propagating, so the thread never crashes silently.

        Args:
            spore_config: Spore dict (must have ``handler_type: internal_thread``).
            task_prompt:  Raw task description forwarded to the executor.
            eu_budget:    EU budget ceiling; capped to 0.1 EU per task.
            soul_context: Optional soul role context forwarded to the executor.

        Returns:
            A :class:`WorkerHandle` with ``state=ACTIVE``, ``pid=thread.ident``,
            and ``process=None``.
        """
        # Lazy import to avoid circular dep at module load time
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus
        except ImportError:
            from engine.result_bus import ResultBus  # type: ignore[no-redef]

        spore_id = spore_config.get("id", "unknown")
        capabilities: list[str] = spore_config.get("capabilities", [])
        worker_id = f"worker_{spore_id}_{uuid.uuid4().hex[:8]}"

        # ── Standard identity injection (into os.environ for thread visibility) ──
        _thread_env: dict[str, str] = {}
        self._inject_identity(
            worker_id=worker_id,
            spore_config=spore_config,
            env=_thread_env,
            soul_context=soul_context,
        )
        # Internal threads share the parent process env; set vars for any thread-local reads
        for _k, _v in _thread_env.items():
            os.environ.setdefault(_k, _v)

        result_bus = ResultBus.get_instance()
        cancel_event = threading.Event()

        thread = threading.Thread(
            target=_thread_worker,
            kwargs={
                "worker_id": worker_id,
                "spore_id": spore_id,
                "task_prompt": task_prompt,
                "soul_context": soul_context,
                "eu_budget": eu_budget,
                "result_bus": result_bus,
                "cancel_event": cancel_event,
            },
            daemon=True,
            name=f"swarm-{worker_id[:28]}",
        )
        thread.start()

        now = time.time()
        handle = WorkerHandle(
            worker_id=worker_id,
            spore_id=spore_id,
            pid=thread.ident or 0,  # thread.ident is set after start()
            state=WorkerState.ACTIVE,
            eu_budget=eu_budget,
            eu_consumed=0.0,
            started_at=now,
            last_heartbeat=now,
            capabilities=capabilities,
            process=None,  # no subprocess for internal threads
        )

        with self._lock:
            self._handles[worker_id] = handle
            self._threads[worker_id] = thread
            self._cancel_events[worker_id] = cancel_event

        logger.info(
            f"[Hatcher] ✅ Internal thread worker '{worker_id}' hatched "
            f"(thread_ident={thread.ident}, eu_budget={eu_budget})"
        )
        _emit_hatcher_event(
            "hatcher.worker.hatched", {"worker_id": worker_id, "handler": "internal_thread"}
        )
        return handle

    # ─── Identity injection (all three handler types) ─────────────────────────

    def _inject_identity(
        self,
        worker_id: str,
        spore_config: dict[str, Any],
        env: dict[str, str],
        context_file: str = "",
        mcp_endpoint: str = "",
        soul_context: dict | None = None,
    ) -> None:
        """Inject standard BOS identity env vars into *env* (mutates in place).

        Called by all three handler types so that every spawned worker—regardless
        of how it is launched—exposes a uniform identity surface readable via
        :meth:`WorkerIdentity.from_env`.

        Injected for **all** handler types:
            ``BOS_WORKER_ID``, ``BOS_ROLE_ID``, ``BOS_TASK_ID``,
            ``BOS_SESSION_ID``

        Injected only when *soul_context* is not ``None``:
            ``BOS_SOUL_PATH``

        Injected for ``agent_cli`` only (when *context_file* / *mcp_endpoint*
        are non-empty):
            ``BOS_MCP_ENDPOINT``, ``BOS_CONTEXT_FILE``

        Args:
            worker_id:     Unique worker identifier for this worker.
            spore_config:  Spore dict (sourced for role_id, task_id, session_id).
            env:           Mutable env dict to update.
            context_file:  Path to the ``.bos_worker_*.json`` file (agent_cli only).
            mcp_endpoint:  MCP server URL (agent_cli only).
            soul_context:  Optional soul role context dict; when provided,
                           ``BOS_SOUL_PATH`` is injected so the worker can
                           locate the project SOUL.md.
        """
        role_id = spore_config.get("role_id", spore_config.get("id", "unknown"))
        task_id = spore_config.get("task_id", f"task-{worker_id[:8]}")
        session_id = spore_config.get("session_id", os.environ.get("BOS_SESSION_ID", ""))

        env["BOS_WORKER_ID"] = worker_id
        env["BOS_ROLE_ID"] = role_id
        env["BOS_TASK_ID"] = task_id
        env["BOS_SESSION_ID"] = session_id

        if soul_context is not None:
            soul_path = str(Path(_project_root) / "SOUL.md") if _project_root else "SOUL.md"
            env["BOS_SOUL_PATH"] = soul_path
            control_plane = str(
                soul_context.get(
                    "control_plane",
                    "cockpit" if soul_context.get("cockpit_mode") else "",
                )
            )
            if control_plane:
                env["BOS_CONTROL_PLANE"] = control_plane
            controller_session_id = str(
                soul_context.get("controller_session_id", soul_context.get("session_id", ""))
            )
            controller_node_id = str(
                soul_context.get("controller_node_id", soul_context.get("node_id", ""))
            )
            if controller_session_id:
                env["BOS_CONTROLLER_SESSION_ID"] = controller_session_id
            if controller_node_id:
                env["BOS_CONTROLLER_NODE_ID"] = controller_node_id

        if mcp_endpoint:
            env["BOS_MCP_ENDPOINT"] = mcp_endpoint
        if context_file:
            env["BOS_CONTEXT_FILE"] = context_file

    # ─── agent_cli handler ────────────────────────────────────────────────────

    def _hatch_agent_cli(
        self,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict | None = None,
    ) -> WorkerHandle:
        """Spawn an external agent CLI process using the Bootstrap Protocol.

        External Agent Bootstrap Protocol
        ----------------------------------
        This handler implements the contract by which an external agent
        (e.g. a Claude Code session, a custom CLI tool) discovers its
        SharedBrain identity and task assignment **without** any in-process
        coupling.

        **Bootstrap sequence (Hatcher side)**:

        1. Generate a unique *worker_id*.
        2. Build a :class:`~nucleus.interfaces.worker_context.WorkerContext` that
           carries the worker's identity, MCP endpoint, SOUL.md path, and the
           full spore dict as ``task_payload``.
        3. Serialise the context to ``/tmp/.bos_worker_{worker_id}.json`` via
           :func:`~nucleus.interfaces.worker_context.write_worker_context`.
        4. Inject standard identity env vars (``BOS_WORKER_ID``, ``BOS_ROLE_ID``,
           ``BOS_TASK_ID``, ``BOS_SESSION_ID``, ``BOS_SOUL_PATH``) **plus**
           ``BOS_MCP_ENDPOINT`` and ``BOS_CONTEXT_FILE`` into the subprocess
           environment.
        5. Spawn ``spore_config["command"]`` as a **non-blocking**
           :class:`subprocess.Popen` (returns immediately — the external agent
           runs independently).
        6. Return a :class:`~nucleus.interfaces.swarm.WorkerHandle` whose
           ``context_file`` attribute carries the path for callers that need it.

        **Bootstrap sequence (agent side)**::

            import json, os
            ctx = json.load(open(os.environ["BOS_CONTEXT_FILE"]))
            # Available keys:
            # ctx["worker_id"], ctx["role_id"], ctx["task_id"],
            # ctx["mcp_endpoint"], ctx["soul_md_path"], ctx["task_payload"]

        **Posting results back**::

            import importlib
            _mcp = importlib.import_module("organs.D_Gateway.organs.mcp_server")
            _mcp.MCPClient(ctx["mcp_endpoint"]).post_result(
                ctx["task_id"], ctx["worker_id"], success=True, output="..."
            )

        **Context file persistence**: The file at ``BOS_CONTEXT_FILE`` is written
        before the subprocess starts and is **not** cleaned up by the Hatcher.
        The external agent (or its orchestrator) is responsible for removal.

        Args:
            spore_config:  Spore dict.  Must have a ``"command"`` key whose value
                           is either a string (parsed with :func:`shlex.split`) or
                           a list of strings.
            task_prompt:   Raw task description; appended to the command if the
                           template contains ``{TASK_PROMPT}``, otherwise passed
                           via the context file's ``task_payload``.
            eu_budget:     EU budget ceiling for this worker.
            soul_context:  Optional soul role context forwarded as soul env vars.

        Returns:
            A :class:`~nucleus.interfaces.swarm.WorkerHandle` with ``state=ACTIVE``,
            ``pid`` of the spawned process, and ``context_file`` set to the
            absolute path of the written context file.

        Raises:
            ValueError:  ``spore_config`` is missing the ``"command"`` key.
            HatchError:  The subprocess could not be spawned.
        """
        # Lazy import to avoid circular deps at module load time
        try:
            from nucleus.interfaces.worker_context import WorkerContext, write_worker_context
        except ImportError:
            from worker_context import WorkerContext, write_worker_context  # type: ignore[no-redef]
        from nucleus.interfaces.collective_orchestration import (
            orchestration_from_worker_context,
        )
        from nucleus.interfaces.external_onboarding import onboarding_from_worker_context
        try:
            from nucleus.interfaces.cockpit_mode import (
                CockpitBinding,
                apply_cockpit_binding,
            )
        except ImportError:
            CockpitBinding = None  # type: ignore[assignment]
            apply_cockpit_binding = None  # type: ignore[assignment]

        spore_id = spore_config.get("id", "unknown")
        capabilities: list[str] = spore_config.get("capabilities", [])
        worker_id = f"worker_{spore_id}_{uuid.uuid4().hex[:8]}"

        # ── Resolve MCP endpoint ──────────────────────────────────────────────
        mcp_endpoint = os.environ.get("BOS_MCP_ENDPOINT", "http://localhost:7421/mcp")
        try:
            MCPServerManager = __import__(
                "organs.D_Gateway.organs.mcp_server", fromlist=["MCPServerManager"]
            ).MCPServerManager
            _mgr = MCPServerManager.__new__(MCPServerManager)
            # Only call get_endpoint if the manager exposes it without requiring start()
            if hasattr(_mgr, "get_endpoint") and hasattr(_mgr, "actual_port"):
                _mgr.actual_port = int(os.environ.get("BOS_MCP_PORT", "7421"))
                mcp_endpoint = _mgr.get_endpoint()
        except (ImportError, ValueError, TypeError):
            pass  # Fall back to env var / default

        # ── Build context file path ───────────────────────────────────────────
        context_file = f"/tmp/.bos_worker_{worker_id}.json"

        # ── Resolve SOUL.md path ──────────────────────────────────────────────
        soul_md_path = str(Path(_project_root) / "SOUL.md") if _project_root else "SOUL.md"

        # ── Write WorkerContext to temp file ──────────────────────────────────
        ctx = WorkerContext(
            worker_id=worker_id,
            role_id=spore_config.get("role_id", spore_id),
            task_id=spore_config.get("task_id", f"task-{worker_id[:8]}"),
            mcp_endpoint=mcp_endpoint,
            soul_md_path=soul_md_path,
            task_payload=dict(spore_config),  # full spore dict as payload
        )
        orchestration_hint = {}
        if soul_context:
            raw_orchestration_hint = soul_context.get("orchestration", {})
            if isinstance(raw_orchestration_hint, dict):
                orchestration_hint = dict(raw_orchestration_hint)
        if soul_context and soul_context.get("cockpit_mode") and CockpitBinding and apply_cockpit_binding:
            ctx = apply_cockpit_binding(
                ctx,
                CockpitBinding(
                    controller_session_id=str(soul_context.get("session_id", "")),
                    controller_node_id=str(soul_context.get("node_id", "")),
                    owner_id=str(soul_context.get("owner_id", "")),
                    governance_scope=str(soul_context.get("governance_scope", "")),
                    risk_tier=str(soul_context.get("risk_tier", "standard")),
                ),
            )
        if soul_context:
            ctx.governance_status = str(soul_context.get("governance_status", ""))
            raw_history = soul_context.get("governance_history", [])
            if isinstance(raw_history, list):
                ctx.governance_history = [
                    item for item in raw_history if isinstance(item, dict)
                ]
        onboarding = onboarding_from_worker_context(
            ctx,
            channel="agent_cli",
            target=str(spore_config.get("command", "")),
        )
        orchestration = orchestration_from_worker_context(
            ctx,
            goal=str(orchestration_hint.get("goal", task_prompt)),
            target=str(orchestration_hint.get("target", spore_config.get("role_id", spore_id))),
            input_payload=dict(orchestration_hint.get("input_payload", dict(spore_config))),
            orchestration_id=(
                str(orchestration_hint["orchestration_id"])
                if "orchestration_id" in orchestration_hint
                else None
            ),
        )
        ctx.onboarding_channel = onboarding.channel
        ctx.onboarding_target = onboarding.target
        ctx.onboarding_payload = onboarding.to_dict()
        ctx.orchestration_id = orchestration.orchestration_id
        ctx.orchestration_goal = orchestration.goal
        ctx.orchestration_target = orchestration.target
        ctx.orchestration_payload = orchestration.to_dict()
        write_worker_context(ctx, context_file)
        logger.info(
            f"[Hatcher] agent_cli context written to '{context_file}' worker_id='{worker_id}'"
        )

        # ── Build env ─────────────────────────────────────────────────────────
        env_whitelist: list[str] = spore_config.get("env_whitelist", [])
        env = self._build_env(env_whitelist)

        # Standard identity injection (includes MCP + context file)
        self._inject_identity(
            worker_id=worker_id,
            spore_config=spore_config,
            env=env,
            context_file=context_file,
            mcp_endpoint=mcp_endpoint,
            soul_context=soul_context,
        )

        # ── Soul role context injection (optional) ────────────────────────────
        if soul_context:
            env.update(
                {
                    "BOS_SOUL_ROLE_ID": str(soul_context.get("role_id", "")),
                    "BOS_SOUL_PERSONA": str(soul_context.get("persona", "")),
                    "BOS_SOUL_CAPABILITIES": json.dumps(soul_context.get("capabilities", [])),
                    "BOS_SOUL_CONSTRAINTS": json.dumps(soul_context.get("constraints", [])),
                    "BOS_SOUL_CONTEXT": json.dumps(soul_context),
                }
            )

        # ── Resolve command ───────────────────────────────────────────────────
        raw_cmd = spore_config.get("command", "")
        if not raw_cmd:
            raise ValueError(
                f"[Hatcher] agent_cli spore '{spore_id}' is missing the 'command' key."
            )

        # FIX 5-STAR: Generate soul possession prompt for external agent
        possession_prompt = generate_possession_prompt(
            soul_path=soul_md_path,
            context_file=context_file,
            worker_id=worker_id,
            role_id=spore_config.get("role_id", spore_id),
            task_id=spore_config.get("task_id", f"task-{worker_id[:8]}"),
            mcp_endpoint=mcp_endpoint,
        )

        # Inject possession prompt into task_prompt
        full_prompt = f"{possession_prompt}\n\n---\n\n## Your Task\n{task_prompt}"

        if isinstance(raw_cmd, str):
            # Support {TASK_PROMPT} in agent_cli command strings
            cmd = self._build_command(raw_cmd, full_prompt)
        else:
            cmd = list(raw_cmd)

        # ── Spawn non-blocking subprocess ─────────────────────────────────────
        try:
            process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                # No shell=True — security invariant
            )
        except (FileNotFoundError, PermissionError) as exc:
            logger.error(f"[Hatcher] Failed to spawn agent_cli '{cmd[0]}': {exc}")
            raise HatchError(
                f"[Hatcher] Could not spawn agent_cli '{cmd[0]}' for spore '{spore_id}': {exc}"
            ) from exc

        now = time.time()
        handle = WorkerHandle(
            worker_id=worker_id,
            spore_id=spore_id,
            pid=process.pid,
            state=WorkerState.ACTIVE,
            eu_budget=eu_budget,
            eu_consumed=0.0,
            started_at=now,
            last_heartbeat=now,
            capabilities=capabilities,
            process=process,
            context_file=context_file,
        )

        with self._lock:
            self._handles[worker_id] = handle

        logger.info(
            f"[Hatcher] ✅ agent_cli worker '{worker_id}' hatched "
            f"(pid={process.pid}, eu_budget={eu_budget}, context_file='{context_file}')"
        )
        _emit_hatcher_event(
            "hatcher.worker.hatched",
            {"worker_id": worker_id, "pid": process.pid, "handler": "agent_cli"},
        )
        return handle

    # ─── Retry logic ──────────────────────────────────────────────────────────

    def _handle_hatch_failure(
        self,
        error: str,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict | None,
        policy: RetryPolicy,
    ) -> WorkerHandle:
        """Attempt retries with backoff after an initial hatch failure.

        Called when hatch() catches a HatchError/HatchTimeoutError and a
        retry policy is active.  Performs synchronous sleep-and-retry up
        to ``policy.max_attempts`` times.

        Returns the handle from the first successful retry; raises
        :class:`RetryExhaustedError` if all attempts fail.
        """
        spore_id = spore_config.get("id", "unknown")
        handler_type = spore_config.get("handler_type", "cli_subprocess")
        hatch_timeout = float(spore_config.get("hatch_timeout_s", _DEFAULT_HATCH_TIMEOUT_S))
        last_error = error

        for attempt in range(1, policy.max_attempts + 1):
            delay = policy.delay_for_attempt(attempt)
            logger.warning(
                "[Hatcher] Worker for spore '%s' failed (attempt %d/%d). Retrying in %.2fs — %s",
                spore_id,
                attempt,
                policy.max_attempts,
                delay,
                last_error,
            )
            _emit_hatcher_event(
                "hatcher.worker.retry_scheduled",
                {
                    "spore_id": spore_id,
                    "attempt": attempt,
                    "max_attempts": policy.max_attempts,
                    "delay_s": round(delay, 2),
                    "error": last_error,
                },
            )

            time.sleep(delay)

            try:
                handle = self._dispatch_hatch(
                    handler_type,
                    spore_config,
                    task_prompt,
                    eu_budget,
                    hatch_timeout,
                    soul_context,
                )
                logger.info(
                    "[Hatcher] ✅ Retry succeeded for spore '%s' on attempt %d.",
                    spore_id,
                    attempt,
                )
                # Store retry state so callers can inspect history
                with self._lock:
                    self._retry_states[handle.worker_id] = RetryState(
                        attempt_count=attempt,
                        last_error=last_error,
                        spore_config=dict(spore_config),
                        task_prompt=task_prompt,
                        eu_budget=eu_budget,
                        soul_context=soul_context,
                    )
                return handle
            except (HatchError, HatchTimeoutError) as exc:
                last_error = str(exc)

        # All retries exhausted
        self._on_retry_exhausted(spore_id, policy.max_attempts, last_error)
        raise RetryExhaustedError(spore_id, policy.max_attempts, last_error)

    def _schedule_retry(self, worker_id: str, policy: RetryPolicy) -> float:
        """Compute the next retry delay for *worker_id* and update its state.

        Returns the delay in seconds.  The caller is responsible for
        actually sleeping / scheduling.
        """
        with self._lock:
            state = self._retry_states.get(worker_id)
            if state is None:
                return 0.0
            state.attempt_count += 1
            delay = policy.delay_for_attempt(state.attempt_count)
            state.next_retry_at = time.monotonic() + delay
            return delay

    def _on_retry_exhausted(self, worker_id: str, attempts: int, last_error: str) -> None:
        """Emit a dead-letter event and log when all retries are used up."""
        logger.warning(
            "[Hatcher] 💀 Retries exhausted for '%s' after %d attempts. "
            "Last error: %s — sending to dead-letter.",
            worker_id,
            attempts,
            last_error,
        )
        _emit_hatcher_event(
            "hatcher.worker.dead_letter",
            {
                "worker_id": worker_id,
                "attempts": attempts,
                "last_error": last_error,
            },
        )

    def _terminate_thread(self, worker_id: str, reason: str) -> None:
        """Signal a thread worker to stop via its cancellation Event.

        Sets the cancellation :class:`threading.Event` so the thread can exit
        gracefully, then joins with a 5-second timeout.  Because Python threads
        cannot be forcibly killed, callers should treat this as best-effort.

        Args:
            worker_id: ID of the internal-thread worker to terminate.
            reason:    Human-readable reason for logging.
        """
        with self._lock:
            cancel_event = self._cancel_events.get(worker_id)
            thread = self._threads.get(worker_id)

        if cancel_event is not None:
            cancel_event.set()
            logger.info(
                f"[Hatcher] Cancel event set for thread worker '{worker_id}' reason='{reason}'"
            )

        if thread is not None and thread.is_alive():
            thread.join(timeout=5.0)
            if thread.is_alive():
                logger.warning(
                    f"[Hatcher] Thread worker '{worker_id}' still alive "
                    f"after 5s join — cannot forcibly terminate."
                )

        with self._lock:
            self._threads.pop(worker_id, None)
            self._cancel_events.pop(worker_id, None)
            handle = self._handles.get(worker_id)
            if handle is not None:
                handle.state = WorkerState.REAPED

        logger.info(f"[Hatcher] Thread worker '{worker_id}' terminated (reason='{reason}').")
        _emit_hatcher_event(
            "hatcher.worker.terminated",
            {"worker_id": worker_id, "reason": reason, "handler": "internal_thread"},
        )

    def _terminate_process(self, handle: WorkerHandle, reason: str) -> None:
        """SIGTERM → 5s grace period → SIGKILL sequence."""
        process: subprocess.Popen | None = handle.process
        if process is None:
            logger.warning(f"[Hatcher] Worker '{handle.worker_id}' has no process — skipping.")
            return

        if process.poll() is not None:
            logger.debug(f"[Hatcher] Worker '{handle.worker_id}' already exited — no-op.")
            return

        logger.info(
            f"[Hatcher] Terminating worker='{handle.worker_id}' pid={handle.pid} reason='{reason}'"
        )

        # SIGTERM
        try:
            process.send_signal(signal.SIGTERM)
        except ProcessLookupError:
            return  # Already gone

        # 5-second grace period
        try:
            process.wait(timeout=5.0)
            logger.info(f"[Hatcher] Worker '{handle.worker_id}' terminated gracefully.")
        except subprocess.TimeoutExpired:
            logger.warning(
                f"[Hatcher] Worker '{handle.worker_id}' did not exit after SIGTERM — sending SIGKILL"
            )
            try:
                process.send_signal(signal.SIGKILL)
                process.wait(timeout=3.0)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                pass

        with self._lock:
            if handle.worker_id in self._handles:
                self._handles[handle.worker_id].state = WorkerState.REAPED
        _emit_hatcher_event(
            "hatcher.worker.terminated",
            {"worker_id": handle.worker_id, "reason": reason, "handler": "cli_subprocess"},
        )

    # ─── BaseMembrane.call dispatch ───────────────────────────────────────────

    def _handle_hatch(self, params: dict[str, Any]) -> dict[str, Any]:
        spore_config = params.get("spore_config", {})
        task_prompt = params.get("task_prompt", "")
        eu_budget = float(params.get("eu_budget", 1000.0))
        soul_context = params.get("soul_context", None)
        retry_policy_raw = params.get("retry_policy", None)
        retry_policy: RetryPolicy | None = None
        if isinstance(retry_policy_raw, dict):
            retry_policy = RetryPolicy(**retry_policy_raw)
        elif isinstance(retry_policy_raw, RetryPolicy):
            retry_policy = retry_policy_raw
        try:
            handle = self.hatch(
                spore_config,
                task_prompt,
                eu_budget,
                soul_context=soul_context,
                retry_policy=retry_policy,
            )
            return {
                "status": "ok",
                "worker_id": handle.worker_id,
                "pid": handle.pid,
                "state": handle.state.value,
            }
        except (HatchError, HatchTimeoutError, RetryExhaustedError, ValueError) as exc:
            logger.error(f"[Hatcher] Hatch failed: {exc}")
            raise

    def _handle_terminate(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        reason = params.get("reason", "api_request")
        self.terminate(worker_id, reason=reason)
        return {"status": "ok", "worker_id": worker_id}
