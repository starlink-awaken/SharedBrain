from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


"""
---
Type: Module
Status: ACTIVE
Layer: L3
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

import logging
import os
from pathlib import Path

_log = logging.getLogger(__name__)

"""
---
Type: Bootloader
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# 🚀 B-OS 微内核点火器 (Microkernel Bootloader)

_SUBSYSTEM_ORGANS = (
    "nucleus/Z-Microkernel/organs",
    "organs/D-Genesis/organs",
    "organs/D-Immunity/organs",
    "organs/D-Memory/organs",
    "organs/D-Economy/organs",
    "organs/D-Execution/organs",
    "organs/D-Excretion/organs",
)


def _resolve_workspace() -> Path:
    """Resolve the repository root used for bootstrap validation."""
    configured_root = os.environ.get("BOS_ROOT")
    if configured_root:
        return Path(configured_root).expanduser().resolve()
    return Path(__file__).resolve().parents[3]


def ignition() -> None:
    """Validate that the expected bootstrap subsystems exist under the repo root.

    Historically this function mutated ``sys.path`` at runtime. That behavior
    makes initialization order implicit and brittle, so ignition is now a pure
    bootstrap validation step.
    """
    workspace = _resolve_workspace()
    connected: list[str] = []
    missing: list[str] = []

    for rel_path in _SUBSYSTEM_ORGANS:
        full_path = workspace / rel_path
        if full_path.exists():
            connected.append(rel_path)
        else:
            missing.append(rel_path)

    _log.debug(
        "[Ignition] workspace=%s connected=%d missing=%d",
        workspace,
        len(connected),
        len(missing),
    )


if __name__ == "__main__":
    ignition()
