from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Hatch Runtime ≡ Module
# 内涵 ≝ {Hatch, Runtime}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, HatchRuntime)}
# 功能 ⊢ {Hatch_Runtime, Init_Hatch, Validate_Runtime}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import json
import subprocess
import time
from collections.abc import Callable
from typing import Any

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState


class WorkerProcessExitedError(RuntimeError):
    """Raised when a worker subprocess exits before startup is confirmed."""

    def __init__(self, *, worker_id: str, returncode: int, stdout: str, stderr: str) -> None:
        super().__init__(
            f"Worker '{worker_id}' exited immediately with rc={returncode}. stderr: {stderr[:500]}"
        )
        self.worker_id = worker_id
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class WorkerProcessStartTimeoutError(TimeoutError):
    """Raised when a worker subprocess never reaches a confirmed running state."""

    def __init__(self, *, worker_id: str, hatch_timeout: float) -> None:
        super().__init__(
            f"Worker '{worker_id}' did not start within {hatch_timeout}s"
        )
        self.worker_id = worker_id
        self.hatch_timeout = hatch_timeout


def build_active_worker_handle(
    *,
    worker_id: str,
    spore_id: str,
    pid: int,
    eu_budget: float,
    capabilities: list[str],
    started_at: float,
    process: subprocess.Popen[bytes] | None = None,
    context_file: str = "",
) -> WorkerHandle:
    """Build a live ACTIVE WorkerHandle for any hatch path."""
    return WorkerHandle(
        worker_id=worker_id,
        spore_id=spore_id,
        pid=pid,
        state=WorkerState.ACTIVE,
        eu_budget=eu_budget,
        eu_consumed=0.0,
        started_at=started_at,
        last_heartbeat=started_at,
        capabilities=capabilities,
        process=process,
        context_file=context_file,
    )


def inject_soul_env(
    env: dict[str, str],
    soul_context: dict[str, Any] | None,
) -> None:
    """Project soul-context fields into a worker environment."""
    if not soul_context:
        return
    env.update(
        {
            "BOS_SOUL_ROLE_ID": str(soul_context.get("role_id", "")),
            "BOS_SOUL_PERSONA": str(soul_context.get("persona", "")),
            "BOS_SOUL_CAPABILITIES": json.dumps(soul_context.get("capabilities", [])),
            "BOS_SOUL_CONSTRAINTS": json.dumps(soul_context.get("constraints", [])),
            "BOS_SOUL_CONTEXT": json.dumps(soul_context),
        }
    )


def spawn_worker_process(
    *,
    cmd: list[str],
    env: dict[str, str],
    cwd: str | None = None,
    popen: Callable[..., subprocess.Popen[bytes]] | None = None,
) -> subprocess.Popen[bytes]:
    """Spawn a non-blocking worker subprocess with captured stdio pipes."""
    spawn = subprocess.Popen if popen is None else popen
    kwargs: dict[str, object] = {
        "env": env,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
    }
    if cwd is not None:
        kwargs["cwd"] = cwd
    return spawn(
        cmd,
        **kwargs,
    )


def wait_for_worker_process_start(
    *,
    process: subprocess.Popen[bytes],
    worker_id: str,
    hatch_timeout: float,
    monotonic: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    poll_interval_s: float = 0.25,
) -> None:
    """Wait until a subprocess is confirmed running or fails fast with diagnostics."""
    deadline = monotonic() + hatch_timeout
    while monotonic() < deadline:
        rc = process.poll()
        if rc is None:
            return
        stdout_bytes = process.stdout.read() if process.stdout else b""
        stderr_bytes = process.stderr.read() if process.stderr else b""
        stdout = stdout_bytes.decode("utf-8", errors="replace")
        stderr = stderr_bytes.decode("utf-8", errors="replace")
        raise WorkerProcessExitedError(
            worker_id=worker_id,
            returncode=rc,
            stdout=stdout,
            stderr=stderr,
        )
        sleep(poll_interval_s)
    process.kill()
    raise WorkerProcessStartTimeoutError(
        worker_id=worker_id,
        hatch_timeout=hatch_timeout,
    )
