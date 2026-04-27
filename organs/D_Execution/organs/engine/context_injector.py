from __future__ import annotations

import logging
import os
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: Any) -> None:
            pass


"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/organs/engine/context_injector.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
Holographic Context Injection (HCI) Engine

Compiles multi-dimensional context (Role, Rules, Memory, Project Consensus)
into a dense, non-redundant payload for spawning external CLIs.
"""
_log = logging.getLogger(__name__)


class ContextInjector(BaseMembrane):
    @staticmethod
    def generate_hifi_prompt(persona: str, task_msg: dict, workspace_path: str) -> str:
        """
        Generates a High-Fidelity (.hifi) density prompt.
        Instead of loading 10MB of history, we give the Agent pointers to its memory and rules.
        """
        # Base Identity
        prompt = f"IDENTITY: You are {persona} running in B-OS Swarm Mode.\n"
        prompt += f"TASK: {task_msg.get('summary')}\n"
        prompt += f"DETAILS: {task_msg.get('content')}\n"

        # 1. Rules & Genesis Consensus (Pointers instead of full text)
        prompt += "\n[GENESIS RULES]\n"
        prompt += "- Strictly follow Rule-R (Resource) and Rule-A (Aesthetics).\n"
        prompt += "- Consult `nucleus/Z-Core/L2-Law/` if unsure about system rules.\n"

        # 2. Workspace Isolation
        prompt += "\n[WORKSPACE]\n"
        prompt += f"- Your physical sandbox is bounded to: {workspace_path}\n"
        prompt += "- Do NOT modify files outside this directory unless via explicit tools.\n"

        # 3. Project Memory & Group History
        # We tell the CLI *where* to find context rather than dumping it all.
        prompt += "\n[PROJECT MEMORY & HISTORY]\n"
        prompt += (
            "- Read `.agent/project_consensus.md` for project-level architectural decisions.\n"
        )
        prompt += (
            "- Use the `agent_receive` MCP tool if you need to read recent Swarm discussions.\n"
        )

        # 4. Return Protocol
        prompt += "\n[EXIT PROTOCOL]\n"
        prompt += "- When finished, use the `agent_send` MCP tool to reply to Orchestrator.\n"
        prompt += "- Exit your process cleanly (exit 0).\n"

        # 5. Omni-Command Prefix
        prompt += "\n[OMNI-COMMAND]\n"
        prompt += "- When user input starts with @bos, use MCP tool to forward to B-OS kernel.\n"

        return prompt

    @staticmethod
    def prepare_environment(persona: str, workspace_path: str) -> dict:
        """
        Injects capability pointers via Environment Variables.
        """
        env = os.environ.copy()
        env["BOS_ROLE_NAME"] = persona
        env["BOS_WORKSPACE"] = workspace_path

        # Point the CLI to the B-OS MCP Server for Tools, Skills, and Memories
        # If the CLI (like Claude Code) supports auto-connecting via ENV
        env["MCP_SERVER_URL"] = "bos-mcp-server"

        # If the CLI relies on a specific local config, we can point it there
        env["CLAUDE_CONFIG_DIR"] = os.path.join(workspace_path, ".claude")

        return env
