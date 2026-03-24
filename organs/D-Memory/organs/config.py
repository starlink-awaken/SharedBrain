from __future__ import annotations

import logging
import os
from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/organs/config.py'
Tags:
- auto-metadata
Authority: organs/D-Memory/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
B-OS Unified Configuration — Single source of truth for all runtime config.

Usage:
    from config import BosConfig
    root = BosConfig.ROOT
    port = BosConfig.DAEMON_PORT

All values are read from environment variables at import time.
Override any value by setting the corresponding BOS_* / SHAREDBRAIN_* env var.
"""

_log = logging.getLogger(__name__)
# Project root: 3 levels up from nucleus/Z-Microkernel/organs/config.py
_DEFAULT_ROOT = Path(__file__).resolve().parents[3]


# Project root: 3 levels up from nucleus/Z-Microkernel/organs/config.py
_DEFAULT_ROOT = Path(__file__).resolve().parents[3]


class BosConfig(BaseMembrane):
    # ── Core paths ────────────────────────────────────────────────────────
    ROOT: Path = Path(os.environ.get("BOS_ROOT", str(_DEFAULT_ROOT)))

    # ── Daemon ────────────────────────────────────────────────────────────
    DAEMON_HOST: str = os.environ.get("BOS_DAEMON_HOST", "127.0.0.1")
    DAEMON_PORT: int = int(os.environ.get("BOS_DAEMON_PORT", "7420"))

    @classmethod
    def daemon_url(cls) -> str:
        return os.environ.get("BOS_DAEMON_URL", f"http://{cls.DAEMON_HOST}:{cls.DAEMON_PORT}")

    # ── External services ─────────────────────────────────────────────────
    OLLAMA_URL: str = os.environ.get("BOS_OLLAMA_URL", "http://localhost:11434")
    LLM_KEY: str | None = os.environ.get("BOS_LLM_KEY")
    LLM_BASE_URL: str = os.environ.get("BOS_LLM_BASE_URL", "https://api.openai.com/v1")
    LLM_MODEL: str = os.environ.get("BOS_LLM_MODEL", "gpt-4o-mini")

    # ── Data files (relative to ROOT) ─────────────────────────────────────
    HIFI_PATH: str = os.environ.get("BOS_HIFI_PATH", "support/docs/full_system.hifi.json")
    MEMORY_DB: str = os.environ.get(
        "BOS_MEMORY_DB", str(ProjectPaths.get_db_path("memory", "memory.db"))
    )
    ECONOMY_DB: str = os.environ.get(
        "BOS_ECONOMY_DB", str(ProjectPaths.get_db_path("economy", "metabolic.db"))
    )
    COGNITIVE_DB: str = os.environ.get(
        "BOS_COGNITIVE_DB", str(ProjectPaths.get_core_db_path("cognitive.db"))
    )
    AUDIT_DB: str = os.environ.get("BOS_AUDIT_DB", "data/db/organs/immunity/ACT-audit.db")
    TASK_DB: str = os.environ.get(
        "BOS_TASK_DB", str(ProjectPaths.get_db_path("execution", "task_state.db"))
    )

    # ── Runtime directories (absolute, default under /tmp) ────────────────
    MEMORY_DIR: Path = Path(os.environ.get("BOS_MEMORY_DIR", "/tmp/sharedbrain/memory"))
    WORKSPACE_DIR: Path = Path(os.environ.get("BOS_WORKSPACE_DIR", "/tmp/sharedbrain/workspaces"))
    SHARED_DIR: Path = Path(os.environ.get("BOS_SHARED_DIR", "/tmp/sharedbrain/shared"))
    STAGING_DIR: Path = Path(os.environ.get("BOS_STAGING_DIR", "/tmp/sharedbrain/staging"))
    QUARANTINE_DIR: Path = Path(os.environ.get("BOS_QUARANTINE_DIR", "/tmp/sharedbrain/quarantine"))

    # ── Sandbox limits ────────────────────────────────────────────────────
    AGENT_QUOTA_BYTES: int = int(
        os.environ.get("BOS_AGENT_QUOTA_BYTES", str(1 * 1024 * 1024 * 1024))
    )
    MAX_SANDBOXES: int = int(os.environ.get("BOS_MAX_SANDBOXES", "20"))

    # ── Security / identity ───────────────────────────────────────────────
    SOVEREIGN_KEY: str = os.environ.get("SHAREDBRAIN_SOVEREIGN_KEY", "sharedbrain-default-key")
    USER_CIRCLE: str | None = os.environ.get("SHAREDBRAIN_USER_CIRCLE")
    DEFAULT_ROLE: str = os.environ.get("BOS_DEFAULT_ROLE", "developer")
    AGENT_ROLE: str | None = os.environ.get("BOS_AGENT_ROLE")
    NETWORK_ALLOWED: bool = os.environ.get("BOS_NETWORK_ALLOWED", "false").lower() == "true"

    # ── Memory decay rates (per second) ─────────────────────────────────────
    # λ = 0.0001 → ~3h decay to 0.7
    # λ = 0.00001 → ~30h decay to 0.7
    # λ = 0.000001 → ~300h decay to 0.7
    # λ = 0.001 → ~18min decay to 0.7
    MEMORY_DECAY_TASK_CONTEXT: float = float(os.environ.get("BOS_MEM_DECAY_TASK", "0.0001"))
    MEMORY_DECAY_USER_PREFERENCE: float = float(os.environ.get("BOS_MEM_DECAY_PREF", "0.00001"))
    MEMORY_DECAY_SYSTEM_KNOWLEDGE: float = float(os.environ.get("BOS_MEM_DECAY_SYS", "0.000001"))
    MEMORY_DECAY_TEMPORARY: float = float(os.environ.get("BOS_MEM_DECAY_TEMP", "0.001"))
