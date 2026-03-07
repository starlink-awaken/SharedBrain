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
# 内涵 ≝ {WorkerContext, read_worker_context, write_worker_context}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, WorkerContext)}
# 功能 ⊢ {Read_Context, Write_Context, Validate_Context}
# =============================================================================

import json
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
        mcp_endpoint:   Full URL of the BOS MCP Server (e.g. "http://localhost:7433/mcp").
        soul_md_path:   Absolute path to the SOUL.md file that defines the worker's persona.
        task_payload:   Arbitrary task-specific data (goals, constraints, inputs).
    """

    worker_id: str
    role_id: str
    task_id: str
    mcp_endpoint: str
    soul_md_path: str
    task_payload: dict[str, Any] = field(default_factory=dict)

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
    )
