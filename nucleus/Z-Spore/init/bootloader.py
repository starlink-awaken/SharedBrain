"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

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

from nucleus.Z_Spore.engine.env_resolver import Config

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

import sys
from pathlib import Path


def ignition():
    """点火：自动接驳全域分形子系统的器官神经"""
    workspace = Path(Config.get_root())

    # 核心接驳路径
    subsystem_organs = [
        "nucleus/Z-Microkernel/organs",
        "organs/D-Genesis/organs",
        "organs/D-Immunity/organs",
        "organs/D-Memory/organs",
        "organs/D-Economy/organs",
        "organs/D-Execution/organs",
        "organs/D-Excretion/organs",
    ]

    for rel_path in subsystem_organs:
        full_path = workspace / rel_path
        if full_path.exists() and str(full_path) not in sys.path:
            sys.path.append(str(full_path))
            # _log.info("🔌 [Ignition] 已接驳神经元: {rel_path}")

    # 环境验证
    # _log.info("🔥 [Ignition] 微内核点火成功。系统进入全息运行态。")


if __name__ == "__main__":
    ignition()
