"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: nucleus/interfaces
Constraint: "Must be readable by external processes (Claude Code, CLI agents)"
Summary: "WorkerContext — identity + task context for cross-process swarm workers."
Tags:
  - worker
  - context
  - mcp
  - swarm
---

WorkerContext — identity and task-context carrier for SharedBrain swarm workers.

External agents (Claude Code, CLI tools) discover their identity and MCP endpoint
by reading a ``.bos_worker_context.json`` file written to their working directory.
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# WorkerContext ≡ Module
# 内涵 ≝ {WorkerContext, read_worker_context, write_worker_context,
#          WorkerExecutionBounds, MaxIterationsExceeded, enforce_bounds}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, WorkerContext)}
# 功能 ⊢ {Read_Context, Write_Context, Validate_Context, Enforce_Bounds}
# =============================================================================
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class WorkerContext:
    """Identity and task-context carrier for a swarm worker process.

    Written to ``.bos_worker_context.json`` in the worker's working directory
    so that external agents (Claude Code, CLI tools) can discover their
    assignment and MCP endpoint without any in-process coupling.

    Attributes:
        worker_id:      Unique worker identifier (e.g. "w-abc123").
        role_id:        Spore / role template ID (e.g. "role-coder-v1").
        task_id:        The specific task this worker is executing.
        mcp_endpoint:   Full URL of the BOS MCP Server (e.g. "http://localhost:7421/mcp").
        soul_md_path:   Absolute path to the SOUL.md file that defines the worker's persona.
        task_payload:   Arbitrary task-specific data (goals, constraints, inputs).
    """

    worker_id: str
    role_id: str
    task_id: str
    mcp_endpoint: str
    soul_md_path: str
    task_payload: dict[str, Any] = field(default_factory=dict)

    # Injected memory slices — populated by HoloMemoryInjector at spawn time
    memory_context: list = field(default_factory=list)

    # Injected knowledge graph slices — populated by KnowledgeInjector at spawn time
    knowledge_context: list = field(default_factory=list)

    # FIX 5-STAR: Soul possession confirmation - external agent must write back
    # after reading SOUL.md to confirm "possession" is complete.
    # This enables tracking whether the agent has actually loaded the project constitution.
    soul_loaded: bool = False

    # Schema version for forward-compat
    _schema_version: str = field(default="1.0", init=False, repr=False)


# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

_DEFAULT_FILENAME = ".bos_worker_context.json"


def write_worker_context(ctx: WorkerContext, path: str) -> None:
    """Serialise *ctx* to a JSON file at *path*.

    Creates parent directories if they don't already exist.

    Args:
        ctx:  :class:`WorkerContext` to persist.
        path: Absolute or relative file path (e.g. ``".bos_worker_context.json"``).
    """
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    data = asdict(ctx)
    # Remove the private schema version key that asdict includes
    data.pop("_schema_version", None)
    data["schema_version"] = ctx._schema_version

    dest.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def read_worker_context(path: str) -> WorkerContext:
    """Deserialise a :class:`WorkerContext` from *path*.

    Args:
        path: Path to the ``.bos_worker_context.json`` file.

    Returns:
        Populated :class:`WorkerContext`.

    Raises:
        FileNotFoundError: If *path* does not exist.
        ValueError:        If the file is not valid JSON or is missing required fields.
    """
    src = Path(path)
    if not src.exists():
        raise FileNotFoundError(f"Worker context file not found: {path}")

    try:
        data: dict = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in worker context file '{path}': {exc}") from exc

    # Extract known fields; ignore unknown keys for forward-compat
    required = ("worker_id", "role_id", "task_id", "mcp_endpoint", "soul_md_path")
    missing = [k for k in required if k not in data]
    if missing:
        raise ValueError(f"Worker context file missing required fields: {missing}")

    return WorkerContext(
        worker_id=data["worker_id"],
        role_id=data["role_id"],
        task_id=data["task_id"],
        mcp_endpoint=data["mcp_endpoint"],
        soul_md_path=data["soul_md_path"],
        task_payload=data.get("task_payload", {}),
        memory_context=data.get("memory_context", []),
        knowledge_context=data.get("knowledge_context", []),
    )


# ---------------------------------------------------------------------------
# WorkerIdentity — lightweight env-var-based identity carrier
# ---------------------------------------------------------------------------

@dataclass
class WorkerIdentity:
    """Standardised identity for any SharedBrain SwarmWorker handler type.

    Populated from env vars at process startup so that all three handler types
    (``cli_subprocess``, ``internal_thread``, ``agent_cli``) share a uniform
    identity surface.

    Attributes:
        worker_id:    Unique worker identifier (e.g. ``"worker_analyst_a1b2c3d4"``).
        role_id:      Spore / role template ID (e.g. ``"analyst"``).
        task_id:      The specific task this worker is executing.
        session_id:   Orchestration session identifier.
        soul_path:    Absolute path to the SOUL.md governing this worker.
        mcp_endpoint: Full URL of the BOS MCP Server (``agent_cli`` only).
        context_file: Path to the ``.bos_worker_*.json`` context file (``agent_cli`` only).
    """

    worker_id: str
    role_id: str
    task_id: str
    session_id: str
    soul_path: str
    mcp_endpoint: str = ""
    context_file: str = ""

    @classmethod
    def from_env(cls) -> WorkerIdentity:
        """Construct a :class:`WorkerIdentity` from the current process environment.

        Reads the standard BOS env vars injected by :meth:`Hatcher._inject_identity`.

        Returns:
            Populated :class:`WorkerIdentity`.

        Example::

            identity = WorkerIdentity.from_env()
            print(identity.worker_id)
        """
        return cls(
            worker_id=os.environ.get("BOS_WORKER_ID", ""),
            role_id=os.environ.get("BOS_ROLE_ID", ""),
            task_id=os.environ.get("BOS_TASK_ID", ""),
            session_id=os.environ.get("BOS_SESSION_ID", ""),
            soul_path=os.environ.get("BOS_SOUL_PATH", ""),
            mcp_endpoint=os.environ.get("BOS_MCP_ENDPOINT", ""),
            context_file=os.environ.get("BOS_CONTEXT_FILE", ""),
        )


# ---------------------------------------------------------------------------
# ADR-015: Worker Execution Safety Bounds
# ---------------------------------------------------------------------------


class MaxIterationsExceeded(RuntimeError):
    """Raised when a worker exceeds its configured iteration ceiling (ADR-015)."""


@dataclass
class WorkerExecutionBounds:
    """Safety bounds for worker execution loops.

    Enforces ADR-015: every worker must declare an iteration ceiling and
    activate a mandatory fallback if that ceiling is exceeded (US-29).

    Attributes:
        max_iterations:     Maximum number of execution iterations allowed.
                            Defaults to 15 per ADR-015.
        worker_timeout_sec: Wall-clock timeout in seconds for the full run.
        fallback_on_exceed: When *True* (default) the runtime must trigger a
                            safe fallback rather than crashing on excess.
    """

    max_iterations: int = 15  # ADR-015 default
    worker_timeout_sec: int = 300
    fallback_on_exceed: bool = True  # US-29: mandatory fallback


def enforce_bounds(iteration: int, bounds: WorkerExecutionBounds) -> None:
    """Raise :class:`MaxIterationsExceeded` if *iteration* exceeds the limit.

    Args:
        iteration: Current (1-based) iteration counter.
        bounds:    :class:`WorkerExecutionBounds` to check against.

    Raises:
        MaxIterationsExceeded: When ``iteration > bounds.max_iterations``.
    """
    if iteration > bounds.max_iterations:
        raise MaxIterationsExceeded(
            f"Worker exceeded maximum iterations: {iteration} > {bounds.max_iterations}"
        )
