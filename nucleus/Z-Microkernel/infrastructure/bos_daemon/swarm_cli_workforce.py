from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""

# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---

"""CLI avatar workforce specs and lifecycle helpers for daemon swarm bootstrap."""

from collections.abc import Iterable
from typing import Any

__all__ = ["start_cli_avatar_workers", "stop_cli_avatar_workers"]

_CLI_WORKFORCE = (
    {
        "id": "claude-code-worker",
        "cmd": ("claude", "--dangerously-skip-permissions", "-p", "{TASK_PROMPT}"),
        "persona": "Claude Code CLI — code generation & analysis",
        "caps": ("code.generation.*", "code.review.*", "code.debug.*", "code.architecture.*"),
    },
    {
        "id": "codex-worker",
        "cmd": ("codex", "-p", "{TASK_PROMPT}"),
        "persona": "OpenAI Codex CLI — code generation & review",
        "caps": ("code.generation.*", "code.debug.*", "code.test.*"),
    },
    {
        "id": "opencode-worker",
        "cmd": ("opencode", "-m", "-p", "{TASK_PROMPT}"),
        "persona": "OpenCode CLI — code generation & debugging",
        "caps": ("code.generation.*", "code.debug.*"),
    },
)


def start_cli_avatar_workers(cli_avatar_worker_cls: type[Any] | None, *, logger: Any) -> list[Any]:
    """Instantiate and start the daemon's built-in CLI avatar workers."""
    if cli_avatar_worker_cls is None:
        logger.warning("Skipping CLI avatar workers: CliAvatarWorker not available.")
        return []

    workers: list[Any] = []
    for spec in _CLI_WORKFORCE:
        worker = cli_avatar_worker_cls(
            worker_id=str(spec["id"]),
            cli_command=list(spec["cmd"]),
            persona=str(spec["persona"]),
            capabilities=list(spec["caps"]),
        )
        worker.start()
        workers.append(worker)
        logger.info(
            "[%s] (Swarm) CLI Avatar Worker online as persona: %s",
            spec["id"],
            spec["persona"],
        )
    return workers


def stop_cli_avatar_workers(workers: Iterable[Any], *, logger: Any) -> None:
    """Stop CLI avatar workers while preserving daemon shutdown progress."""
    for worker in workers:
        try:
            worker.stop()
        except (AttributeError, RuntimeError, OSError, ValueError) as exc:
            logger.warning("Failed to stop CLI avatar worker %r: %s", worker, exc)
