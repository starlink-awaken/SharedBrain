"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================
import os
import sys
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(__file__).parent.parent.parent.parent.resolve()
os.environ.setdefault("BOS_ROOT", str(BOS_ROOT))

_ORGAN_PATHS = [
    BOS_ROOT / "nucleus/Z-Microkernel/organs",
    BOS_ROOT / "organs/D-Economy/organs",
    BOS_ROOT / "organs/D-Memory/organs",
    BOS_ROOT / "organs/D-Immunity/organs",
    BOS_ROOT / "organs/D-Execution/organs",
    BOS_ROOT / "organs/D-Genesis/organs",
]
for _p in _ORGAN_PATHS:
    _s = str(_p)
    if _s not in sys.path:
        sys.path.append(_s)

from intent_digestor import Digestor


@pytest.mark.xfail(
    reason="Digestor.digest() returns empty particles list — metabolism subsystem not fully implemented (TD-012)",
    strict=False,
)
def test_metabolism_smoke():
    """代谢循环冒烟测试: ingest → digest → DB persistence"""
    # 1. 摄入
    intent_text = "对系统进行一次全量架构重构"
    root = Digestor.ingest(intent_text)
    assert root is not None
    assert root.id.startswith("INTENT-")

    # 2. 消化
    sub_particles = Digestor.digest(root)
    assert len(sub_particles) > 0

    # 3. 物理账本校验
    import sqlite3

    db_path = BOS_ROOT / str(ProjectPaths.get_db_path("execution", "tasks.db"))
    assert db_path.exists(), f"Task DB not found: {db_path}"
    conn = sqlite3.connect(str(db_path))
    rows = conn.execute(
        "SELECT id, intent, stage, dependencies FROM metabolic_particles WHERE root_id = ?",
        (root.id,),
    ).fetchall()
    conn.close()
    assert len(rows) > 0, "No particles persisted to DB"


if __name__ == "__main__":
    # Use pytest if called directly to ensure proper reporting
    import pytest

    sys.exit(pytest.main([__file__]))
