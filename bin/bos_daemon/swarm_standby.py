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

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(_REPO_ROOT))
sys.path.insert(0, str(_REPO_ROOT / "nucleus/Z-Microkernel/infrastructure"))

from bos_daemon.swarm import start_swarm_standby_workers  # noqa: F401
