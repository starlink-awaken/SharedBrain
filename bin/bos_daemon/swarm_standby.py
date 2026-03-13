from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Swarm Standby ≡ Module
# 内涵 ≝ {Swarm, Standby}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, SwarmStandby)}
# 功能 ⊢ {Swarm_Standby, Init_Swarm, Validate_Standby}
# =============================================================================

"""Thin shim — delegates to bos_daemon.swarm.

The canonical swarm worker bootstrap now lives at ``bos_daemon/swarm.py``.
This file is kept for backward compatibility.
"""

if __name__ == "__main__" and __package__ is None:
    import os as _os
    import runpy as _runpy
    import sys as _sys

    _repo = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    _sys.path.insert(0, _repo)
    _runpy.run_module("bin.bos_daemon.swarm_standby", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

from nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm import (  # noqa: F401
    start_swarm_standby_workers,
)
