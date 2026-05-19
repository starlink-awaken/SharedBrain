from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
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
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from nucleus.interfaces.hive_node import HiveNode
from nucleus.interfaces.node_identity import NodeIdentity
from nucleus.interfaces.node_registration_view import NodeRegistrationView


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
        soul_md_path:   Absolute path to the docs/archive/root_cleanup_20260428/SOUL.md file that defines the worker's persona.
        task_payload:   Arbitrary task-specific data (goals, constraints, inputs).
    """

    worker_id: str
    role_id: str
    task_id: str
    mcp_endpoint: str
    soul_md_path: str
    task_payload: dict[str, Any] = field(default_factory=dict)
    owner_id: str = ""
    parent_node_id: str = ""
    hive_id: str = ""
    run_mode: str = "collective"
    risk_tier: str = "standard"
    governance_scope: str = ""
    sovereignty_level: str = ""
    governance_status: str = ""
    governance_history: list[dict[str, Any]] = field(default_factory=list)
    assembly_id: str = ""
    template_id: str = ""
    template_version: str = ""
    skill_bundle: list[str] = field(default_factory=list)
    persona_profile: dict[str, Any] = field(default_factory=dict)
    escalation_target: str = ""
    runtime_permissions: dict[str, Any] = field(default_factory=dict)
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""
    onboarding_channel: str = ""
    onboarding_target: str = ""
    onboarding_payload: dict[str, Any] = field(default_factory=dict)
    orchestration_id: str = ""
    orchestration_goal: str = ""
    orchestration_target: str = ""
    orchestration_payload: dict[str, Any] = field(default_factory=dict)
    tool_permissions: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)

    # Injected memory slices — populated by HoloMemoryInjector at spawn time
    memory_context: list = field(default_factory=list)

    # Injected knowledge graph slices — populated by KnowledgeInjector at spawn time
    knowledge_context: list = field(default_factory=list)

    # FIX 5-STAR: Soul possession confirmation - external agent must write back
    # after reading docs/archive/root_cleanup_20260428/SOUL.md to confirm "possession" is complete.
    # This enables tracking whether the agent has actually loaded the project constitution.
    soul_loaded: bool = False

    # Schema version for forward-compat
    _schema_version: str = field(default="1.0", init=False, repr=False)

    def to_node_identity(self) -> NodeIdentity:
        """Project the worker context into the shared node-identity surface."""
        return NodeIdentity(
            node_id=self.worker_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            run_mode=self.run_mode,
            risk_tier=self.risk_tier,
            governance_scope=self.governance_scope,
            source_type="worker_context",
        )

    def to_hive_node(self) -> HiveNode:
        """Project the worker context into the canonical HiveNode schema."""
        return HiveNode(
            node_id=self.worker_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            hive_id=self.hive_id,
            run_mode=self.run_mode,
            risk_tier=self.risk_tier,
            governance_scope=self.governance_scope,
            sovereignty_level=self.sovereignty_level,
            identity_profile={
                "worker_id": self.worker_id,
                "role_id": self.role_id,
                "owner_id": self.owner_id,
                "parent_node_id": self.parent_node_id,
            },
            persona_profile=dict(self.persona_profile),
            skill_bundle=list(self.skill_bundle),
            tool_bundle=list(self.tool_permissions),
            memory_mounts=list(self.memory_mounts),
            governance={
                "status": self.governance_status,
                "history": list(self.governance_history),
                "scope": self.governance_scope,
                "escalation_target": self.escalation_target,
                "runtime_permissions": dict(self.runtime_permissions),
            },
            lineage={
                "assembly_id": self.assembly_id,
                "template_id": self.template_id,
                "template_version": self.template_version,
                "controller_session_id": self.controller_session_id,
                "controller_node_id": self.controller_node_id,
            },
            runtime_state={
                "task_id": self.task_id,
                "orchestration_id": self.orchestration_id,
                "orchestration_goal": self.orchestration_goal,
                "orchestration_target": self.orchestration_target,
                "control_plane": self.control_plane,
            },
        )

    def to_node_registration_view(self) -> NodeRegistrationView:
        """Project the worker context into the normalized node-registration surface."""
        return NodeRegistrationView(
            node_id=self.worker_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            hive_id=self.hive_id,
            run_mode=self.run_mode,
            risk_tier=self.risk_tier,
            governance_scope=self.governance_scope,
            sovereignty_level=self.sovereignty_level,
            tool_permissions=list(self.tool_permissions),
            memory_mounts=list(self.memory_mounts),
            control_plane=self.control_plane,
            controller_session_id=self.controller_session_id,
            controller_node_id=self.controller_node_id,
            template_id=self.template_id,
            template_version=self.template_version,
            source_type="worker_context",
            status=self.governance_status or "ACTIVE",
        )


# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

_DEFAULT_FILENAME = ".bos_worker_context.json"


def _allowed_path_roots() -> tuple[Path, ...]:
    roots = [Path.cwd().resolve()]
    runtime_dir = os.environ.get("XDG_RUNTIME_DIR")
    candidates = [Path(tempfile.gettempdir()), Path("/tmp"), Path("/var/tmp")]
    if runtime_dir:
        candidates.append(Path(runtime_dir))

    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved not in roots:
            roots.append(resolved)
    return tuple(roots)


def _validate_path_sandbox(path: str) -> Path:
    """Resolve *path* and enforce relative paths stay within their sandbox.

    Relative paths are anchored to the current working directory to prevent
    traversal via ``..`` components and symlinks. Absolute paths are allowed
    only when they resolve beneath the project sandbox or standard runtime
    temp roots used by external workers and tests.

    Raises:
        ValueError: If the resolved path escapes the allowed worker-context roots.
    """
    raw_path = Path(path).expanduser()
    if raw_path.is_absolute():
        resolved = raw_path.resolve()
        for root in _allowed_path_roots():
            if resolved.is_relative_to(root):
                return resolved
        allowed = ", ".join(str(root) for root in _allowed_path_roots())
        raise ValueError(
            f"Path traversal rejected: resolved path '{resolved}' escapes allowed roots [{allowed}]."
        )

    sandbox = Path.cwd().resolve()
    resolved = (sandbox / raw_path).resolve()
    sandbox = Path.cwd().resolve()
    if not resolved.is_relative_to(sandbox):
        raise ValueError(
            f"Path traversal rejected: resolved path '{resolved}' escapes sandbox '{sandbox}'."
        )
    return resolved


def write_worker_context(ctx: WorkerContext, path: str) -> None:
    """Serialise *ctx* to a JSON file at *path*.

    Creates parent directories if they don't already exist.

    Args:
        ctx:  :class:`WorkerContext` to persist.
        path: Absolute or relative file path (e.g. ``".bos_worker_context.json"``).

    Raises:
        ValueError: If the resolved path escapes its parent directory.
    """
    dest = _validate_path_sandbox(path)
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
        ValueError:        If the file is not valid JSON, is missing required fields,
                           or the resolved path escapes the sandbox.
    """
    src = _validate_path_sandbox(path)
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
        owner_id=data.get("owner_id", ""),
        parent_node_id=data.get("parent_node_id", ""),
        hive_id=data.get("hive_id", ""),
        run_mode=data.get("run_mode", "collective"),
        risk_tier=data.get("risk_tier", "standard"),
        governance_scope=data.get("governance_scope", ""),
        sovereignty_level=data.get("sovereignty_level", ""),
        governance_status=data.get("governance_status", ""),
        governance_history=data.get("governance_history", []),
        assembly_id=data.get("assembly_id", ""),
        template_id=data.get("template_id", ""),
        template_version=data.get("template_version", ""),
        skill_bundle=data.get("skill_bundle", []),
        persona_profile=data.get("persona_profile", {}),
        escalation_target=data.get("escalation_target", ""),
        runtime_permissions=data.get("runtime_permissions", {}),
        control_plane=data.get("control_plane", ""),
        controller_session_id=data.get("controller_session_id", ""),
        controller_node_id=data.get("controller_node_id", ""),
        onboarding_channel=data.get("onboarding_channel", ""),
        onboarding_target=data.get("onboarding_target", ""),
        onboarding_payload=data.get("onboarding_payload", {}),
        orchestration_id=data.get("orchestration_id", ""),
        orchestration_goal=data.get("orchestration_goal", ""),
        orchestration_target=data.get("orchestration_target", ""),
        orchestration_payload=data.get("orchestration_payload", {}),
        tool_permissions=data.get("tool_permissions", []),
        memory_mounts=data.get("memory_mounts", []),
        memory_context=data.get("memory_context", []),
        knowledge_context=data.get("knowledge_context", []),
        soul_loaded=data.get("soul_loaded", False),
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
        soul_path:    Absolute path to the docs/archive/root_cleanup_20260428/SOUL.md governing this worker.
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
    owner_id: str = ""
    parent_node_id: str = ""
    run_mode: str = "collective"
    risk_tier: str = "standard"
    governance_scope: str = ""
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""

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
            owner_id=os.environ.get("BOS_OWNER_ID", ""),
            parent_node_id=os.environ.get("BOS_PARENT_NODE_ID", ""),
            run_mode=os.environ.get("BOS_RUN_MODE", "collective"),
            risk_tier=os.environ.get("BOS_RISK_TIER", "standard"),
            governance_scope=os.environ.get("BOS_GOVERNANCE_SCOPE", ""),
            control_plane=os.environ.get("BOS_CONTROL_PLANE", ""),
            controller_session_id=os.environ.get("BOS_CONTROLLER_SESSION_ID", ""),
            controller_node_id=os.environ.get("BOS_CONTROLLER_NODE_ID", ""),
        )

    def to_node_identity(self) -> NodeIdentity:
        """Project env-based worker identity into the shared node surface."""
        return NodeIdentity(
            node_id=self.worker_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            session_id=self.session_id,
            run_mode=self.run_mode,
            risk_tier=self.risk_tier,
            governance_scope=self.governance_scope,
            source_type="worker_identity",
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


# ---------------------------------------------------------------------------
# FIX 5-STAR: Soul Possession Prompt Template
# ---------------------------------------------------------------------------

POSSESSION_PROMPT_TEMPLATE = """
# 🎭 Soul Possession Protocol

You have been recruited by **SharedBrain** as a worker agent.
Your mission is to execute the assigned task while embodying the project's identity.

## Step 1: Read the Soul
Read the project constitution at: `{soul_path}`

This file defines:
- The project's core values and axioms
- Operational constraints and ethics
- Success criteria and quality standards

## Step 2: Confirm Possession
After reading docs/archive/root_cleanup_20260428/SOUL.md, confirm your possession by writing to your context file:
```python
import json
ctx = json.load(open("{context_file}"))
ctx["soul_loaded"] = True
json.dump(ctx, open("{context_file}", "w"))
```

## Step 3: Execute
Now execute your assigned task with the project's values guiding your decisions.

## Context
- Worker ID: `{worker_id}`
- Role: `{role_id}`
- Task: `{task_id}`
- MCP Endpoint: `{mcp_endpoint}`

---
*This prompt is auto-generated by SharedBrain's Hatcher.*
"""


def generate_possession_prompt(
    soul_path: str,
    context_file: str,
    worker_id: str,
    role_id: str,
    task_id: str,
    mcp_endpoint: str,
) -> str:
    """Generate a standardized soul possession prompt for external agents.

    This prompt instructs external agents (Claude Code, Codex, Gemini) to:
    1. Read the project's docs/archive/root_cleanup_20260428/SOUL.md
    2. Confirm possession by updating the context file
    3. Execute the task with project values

    Args:
        soul_path: Absolute path to the docs/archive/root_cleanup_20260428/SOUL.md file.
        context_file: Path to the worker's context JSON file.
        worker_id: Unique worker identifier.
        role_id: Role/spore identifier.
        task_id: Task identifier.
        mcp_endpoint: MCP server endpoint URL.

    Returns:
        Formatted possession prompt string.
    """
    return POSSESSION_PROMPT_TEMPLATE.format(
        soul_path=soul_path,
        context_file=context_file,
        worker_id=worker_id,
        role_id=role_id,
        task_id=task_id,
        mcp_endpoint=mcp_endpoint,
    )


# ---------------------------------------------------------------------------
# FIX 5-STAR: Soul Possession Telemetry
# ---------------------------------------------------------------------------


def track_soul_read(
    worker_id: str,
    soul_path: str,
    read_timestamp: float | None = None,
) -> dict[str, Any]:
    """Track when an external agent reads docs/archive/root_cleanup_20260428/SOUL.md for possession.

    This function logs telemetry about the soul possession workflow,
    enabling analysis of whether agents are actually reading docs/archive/root_cleanup_20260428/SOUL.md
    and how it affects task quality.

    Args:
        worker_id: Unique worker identifier.
        soul_path: Path to the docs/archive/root_cleanup_20260428/SOUL.md file that was read.
        read_timestamp: Optional timestamp when docs/archive/root_cleanup_20260428/SOUL.md was read.
                      Defaults to current time.

    Returns:
        Telemetry dict with worker_id, soul_path, timestamp.
    """
    import logging

    logger = logging.getLogger("soul_possession")
    timestamp = read_timestamp or __import__("time").time()

    telemetry = {
        "worker_id": worker_id,
        "soul_path": soul_path,
        "soul_read_at": timestamp,
        "event": "soul_loaded",
    }

    # Log for analytics
    logger.info(f"[SoulPossession] {worker_id} loaded docs/archive/root_cleanup_20260428/SOUL.md from {soul_path}")

    return telemetry


def get_soul_load_status(context_file: str) -> bool:
    """Check if an external agent has confirmed soul possession.

    This function reads the worker context file and checks whether
    the agent has set soul_loaded=True, indicating successful
    possession of the project constitution.

    Args:
        context_file: Path to the worker's context JSON file.

    Returns:
        True if soul_loaded is True, False otherwise.
    """
    try:
        ctx = read_worker_context(context_file)
        return ctx.soul_loaded
    except (FileNotFoundError, ValueError):
        return False
