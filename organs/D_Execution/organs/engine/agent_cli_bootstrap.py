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
# Agent Cli Bootstrap ≡ Agent
# 内涵 ≝ {Agent, Cli, Bootstrap}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AgentCliBootstrap)}
# 功能 ⊢ {Agent_Cli, Cli_Bootstrap, Bootstrap_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import os
import subprocess
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nucleus.Z_Spore.interfaces.collective_orchestration import orchestration_from_worker_context
from nucleus.Z_Spore.interfaces.external_onboarding import onboarding_from_worker_context
from nucleus.Z_Spore.interfaces.swarm import WorkerHandle
from nucleus.Z_Spore.interfaces.worker_context import (
    WorkerContext,
    generate_possession_prompt,
    write_worker_context,
)
from organs.D_Execution.organs.engine.hatch_runtime import (
    build_active_worker_handle,
    inject_soul_env,
    spawn_worker_process,
)


@dataclass(frozen=True, slots=True)
class AgentCliBootstrap:
    worker_id: str
    spore_id: str
    mcp_endpoint: str
    mcp_config_path: str
    context_file: str
    soul_md_path: str
    full_prompt: str


def resolve_agent_cli_mcp_endpoint(default_endpoint: str = "http://localhost:7421/mcp") -> str:
    """Resolve the MCP endpoint for an external agent CLI worker."""
    mcp_endpoint = os.environ.get("BOS_MCP_ENDPOINT", default_endpoint)
    try:
        mcp_manager = __import__(
            "organs.D_Gateway.organs.mcp_server",
            fromlist=["MCPServerManager"],
        ).MCPServerManager
        manager = mcp_manager.__new__(mcp_manager)
        if hasattr(manager, "get_endpoint") and hasattr(manager, "actual_port"):
            manager.actual_port = int(os.environ.get("BOS_MCP_PORT", "7421"))
            mcp_endpoint = manager.get_endpoint()
    except (ImportError, TypeError, ValueError):
        pass
    return mcp_endpoint


def resolve_agent_cli_command(
    *,
    spore_config: dict[str, Any],
    full_prompt: str,
    build_command: Callable[[str, str], list[str]],
) -> list[str]:
    """Resolve the external command for an agent_cli worker."""
    spore_id = str(spore_config.get("id", "unknown"))
    raw_cmd = spore_config.get("command", "")
    if not raw_cmd:
        raise ValueError(
            f"[Hatcher] agent_cli spore '{spore_id}' is missing the 'command' key."
        )
    if isinstance(raw_cmd, str):
        return build_command(raw_cmd, full_prompt)
    return list(raw_cmd)


def inject_agent_cli_soul_env(
    env: dict[str, str],
    soul_context: dict[str, Any] | None,
) -> None:
    """Project soul-context fields into an agent_cli subprocess environment."""
    inject_soul_env(env, soul_context)


def build_agent_cli_handle(
    *,
    worker_id: str,
    spore_id: str,
    process: object,
    eu_budget: float,
    capabilities: list[str],
    context_file: str,
    started_at: float,
) -> WorkerHandle:
    """Build the live WorkerHandle returned by an agent_cli hatch."""
    return build_active_worker_handle(
        worker_id=worker_id,
        spore_id=spore_id,
        pid=process.pid,
        eu_budget=eu_budget,
        started_at=started_at,
        capabilities=capabilities,
        process=process,
        context_file=context_file,
    )


def spawn_agent_cli_process(
    *,
    cmd: list[str],
    env: dict[str, str],
    cwd: str | None = None,
    popen: Callable[..., object] | None = None,
) -> object:
    """Spawn the non-blocking subprocess used by an agent_cli worker."""
    spawn = subprocess.Popen if popen is None else popen
    return spawn_worker_process(cmd=cmd, env=env, cwd=cwd, popen=spawn)


def prepare_agent_cli_bootstrap(
    *,
    spore_config: dict[str, Any],
    task_prompt: str,
    soul_context: dict[str, Any] | None = None,
    project_root: str | Path | None = None,
    context_dir: str | Path | None = None,
) -> AgentCliBootstrap:
    """Prepare the bootstrap payload for an agent_cli worker and persist its context file."""
    try:
        from nucleus.Z_Spore.interfaces.cockpit_mode import (
            CockpitBinding,
            apply_cockpit_binding,
        )
    except ImportError:
        CockpitBinding = None  # type: ignore[assignment]
        apply_cockpit_binding = None  # type: ignore[assignment]

    spore_id = str(spore_config.get("id", "unknown"))
    worker_id = f"worker_{spore_id}_{uuid.uuid4().hex[:8]}"
    mcp_endpoint = resolve_agent_cli_mcp_endpoint()
    if context_dir is None:
        context_dir_path = Path(project_root) / "tmp" if project_root else Path("/tmp")
    else:
        context_dir_path = Path(context_dir)
    context_dir_path.mkdir(parents=True, exist_ok=True)
    context_file = str(context_dir_path / f".bos_worker_{worker_id}.json")
    soul_md_path = str(Path(project_root) / "docs/archive/root_cleanup_20260428/SOUL.md") if project_root else "docs/archive/root_cleanup_20260428/SOUL.md"

    worker_context = WorkerContext(
        worker_id=worker_id,
        role_id=str(spore_config.get("role_id", spore_id)),
        task_id=str(spore_config.get("task_id", f"task-{worker_id[:8]}")),
        mcp_endpoint=mcp_endpoint,
        soul_md_path=soul_md_path,
        task_payload=dict(spore_config),
    )
    orchestration_hint: dict[str, Any] = {}
    if soul_context:
        raw_orchestration_hint = soul_context.get("orchestration", {})
        if isinstance(raw_orchestration_hint, dict):
            orchestration_hint = dict(raw_orchestration_hint)
    if soul_context and soul_context.get("cockpit_mode") and CockpitBinding and apply_cockpit_binding:
        worker_context = apply_cockpit_binding(
            worker_context,
            CockpitBinding(
                controller_session_id=str(soul_context.get("session_id", "")),
                controller_node_id=str(soul_context.get("node_id", "")),
                owner_id=str(soul_context.get("owner_id", "")),
                governance_scope=str(soul_context.get("governance_scope", "")),
                risk_tier=str(soul_context.get("risk_tier", "standard")),
            ),
        )
    if soul_context:
        worker_context.governance_status = str(soul_context.get("governance_status", ""))
        raw_history = soul_context.get("governance_history", [])
        if isinstance(raw_history, list):
            worker_context.governance_history = [
                item for item in raw_history if isinstance(item, dict)
            ]
    onboarding = onboarding_from_worker_context(
        worker_context,
        channel="agent_cli",
        target=str(spore_config.get("command", "")),
    )
    orchestration = orchestration_from_worker_context(
        worker_context,
        goal=str(orchestration_hint.get("goal", task_prompt)),
        target=str(orchestration_hint.get("target", spore_config.get("role_id", spore_id))),
        input_payload=dict(orchestration_hint.get("input_payload", dict(spore_config))),
        orchestration_id=(
            str(orchestration_hint["orchestration_id"])
            if "orchestration_id" in orchestration_hint
            else None
        ),
    )
    worker_context.onboarding_channel = onboarding.channel
    worker_context.onboarding_target = onboarding.target
    worker_context.onboarding_payload = onboarding.to_dict()
    worker_context.orchestration_id = orchestration.orchestration_id
    worker_context.orchestration_goal = orchestration.goal
    worker_context.orchestration_target = orchestration.target
    worker_context.orchestration_payload = orchestration.to_dict()
    write_worker_context(worker_context, context_file)

    possession_prompt = generate_possession_prompt(
        soul_path=soul_md_path,
        context_file=context_file,
        worker_id=worker_id,
        role_id=str(spore_config.get("role_id", spore_id)),
        task_id=str(spore_config.get("task_id", f"task-{worker_id[:8]}")),
        mcp_endpoint=mcp_endpoint,
    )
    full_prompt = f"{possession_prompt}\n\n---\n\n## Your Task\n{task_prompt}"

    # Inject per-worker MCP config via env var pointing to agora proxy
    mcp_config_path = _write_mcp_config(context_dir_path, worker_id, mcp_endpoint)

    return AgentCliBootstrap(
        worker_id=worker_id,
        spore_id=spore_id,
        mcp_endpoint=mcp_endpoint,
        mcp_config_path=str(mcp_config_path),
        context_file=context_file,
        soul_md_path=soul_md_path,
        full_prompt=full_prompt,
    )


# ---------------------------------------------------------------------------
# Hatched-agent MCP configuration injection
# ---------------------------------------------------------------------------


def _write_mcp_config(
    context_dir: Path, worker_id: str, mcp_endpoint: str
) -> Path:
    """Write a worker-specific MCP config file for the spawned agent CLI process.

    The child process is pointed at this file via ``CLAUDE_MCP_CONFIG`` so each
    worker can carry its own resolved MCP endpoint without mutating global
    process environment.
    """
    context_dir.mkdir(parents=True, exist_ok=True)
    config_path = context_dir / f".mcp.{worker_id}.json"

    mcp_config = {
        "mcpServers": {
            "agora": {
                "type": "sse",
                "url": mcp_endpoint,
                "description": "Agora MCP Proxy — KOS search, entity, research & ontology tools (16 tools)",
            }
        }
    }
    try:
        import json as _json

        with open(config_path, "w", encoding="utf-8") as f:
            _json.dump(mcp_config, f, indent=2)
        import logging as _logging

        _logging.getLogger(__name__).info(
            "[AgentCLI] MCP config written to %s (worker=%s)",
            config_path,
            worker_id,
        )
    except (OSError, ImportError) as exc:
        import logging as _logging

        _logging.getLogger(__name__).warning(
            "[AgentCLI] Failed to write MCP config: %s", exc
        )
    return config_path
