import json
import logging
import os
import shlex
import signal
import subprocess
import sys
import time
import uuid
from threading import RLock
from typing import Any

from nucleus.interfaces.swarm import WorkerHandle, WorkerState
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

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

# ─── sys.path injection ───────────────────────────────────────────────────────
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
    if _project_root and _project_root not in sys.path:
        sys.path.insert(0, _project_root)
except OSError:
    pass

_log = logging.getLogger(__name__)

logger = logging.getLogger(__name__)

# ─── Constants ────────────────────────────────────────────────────────────────

_DEFAULT_HATCH_TIMEOUT_S: float = 30.0
_PROCESS_POLL_INTERVAL_S: float = 0.25  # How often to check if process started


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

    def __init__(self) -> None:
        super().__init__(metadata_path="D-Execution/organs/engine/hatcher.py")
        self._lock = RLock()
        # worker_id → WorkerHandle for all hatched workers this instance manages
        self._handles: dict[str, WorkerHandle] = {}
        self.initialize()

    # ─── IOrgan ───────────────────────────────────────────────────────────────

    def initialize(self) -> None:
        super().initialize()
        logger.info("[Hatcher] Initialized.")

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

    # ─── Public API ───────────────────────────────────────────────────────────

    def hatch(
        self,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict | None = None,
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

        logger.info(
            f"[Hatcher] Hatching spore='{spore_id}' handler='{handler_type}' eu={eu_budget}"
        )

        if handler_type == "cli_subprocess":
            return self._hatch_cli_subprocess(
                spore_config, task_prompt, eu_budget, hatch_timeout, soul_context=soul_context
            )
        else:
            raise ValueError(
                f"[Hatcher] Unsupported handler_type='{handler_type}' for spore '{spore_id}'. "
                f"Only 'cli_subprocess' is currently implemented."
            )

    def terminate(self, worker_id: str, reason: str = "explicit_terminate") -> None:
        """Gracefully terminate a managed worker (SIGTERM → 5s → SIGKILL).

        Args:
            worker_id: ID of the worker to terminate.
            reason:    Human-readable termination reason for logging.

        Raises:
            KeyError: If worker_id is unknown to this Hatcher instance.
        """
        with self._lock:
            handle = self._handles.get(worker_id)
        if handle is None:
            raise KeyError(f"[Hatcher] Unknown worker_id='{worker_id}'")
        self._terminate_process(handle, reason=reason)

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
            filtered["PATH"] = os.environ["PATH"]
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
        capabilities: list[str] = spore_config.get("capabilities", [])
        worker_id = f"worker_{spore_config.get('id', 'unknown')}_{uuid.uuid4().hex[:8]}"
        spore_id = spore_config.get("id", "unknown")

        logger.info(f"[Hatcher] Spawning worker={worker_id} cmd={cmd[0]!r} …")

        # ── EU pre-deduction from EnergyLedger (non-blocking; failure is non-fatal) ─
        try:
            from organs.D_Economy.organs.energy_ledger import EnergyLedger
            _ledger = EnergyLedger()
            _ledger.call(
                "consume",
                {
                    "agent_id": worker_id,
                    "amount": eu_budget,
                    "reason": f"swarm_hatch:{spore_id}",
                },
            )
            logger.info(f"[Hatcher] Pre-deducted {eu_budget} EU for worker '{worker_id}'")
        except (TypeError, ValueError, AttributeError) as exc:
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
        return handle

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

    # ─── BaseMembrane.call dispatch ───────────────────────────────────────────

    def _handle_hatch(self, params: dict[str, Any]) -> dict[str, Any]:
        spore_config = params.get("spore_config", {})
        task_prompt = params.get("task_prompt", "")
        eu_budget = float(params.get("eu_budget", 1000.0))
        soul_context = params.get("soul_context", None)
        try:
            handle = self.hatch(spore_config, task_prompt, eu_budget, soul_context=soul_context)
            return {
                "status": "ok",
                "worker_id": handle.worker_id,
                "pid": handle.pid,
                "state": handle.state.value,
            }
        except (HatchError, HatchTimeoutError, ValueError) as exc:
            logger.error(f"[Hatcher] Hatch failed: {exc}")
            raise

    def _handle_terminate(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        reason = params.get("reason", "api_request")
        self.terminate(worker_id, reason=reason)
        return {"status": "ok", "worker_id": worker_id}
