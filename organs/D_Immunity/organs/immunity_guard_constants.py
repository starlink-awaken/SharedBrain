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
# Immunity Guard Constants ≡ Module
# 内涵 ≝ {Immunity, Guard, Constants}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ImmunityGuardConstants)}
# 功能 ⊢ {Immunity_Guard, Guard_Constants, Constants_Init}
# =============================================================================

"""ImmunityGuard module-level constants — single source of truth.

---
Type: Module
Status: ACTIVE
Layer: L3
domain: D-Immunity
---

Extracted from immunity_guard.py to reduce its LOC.  Imported back into
that module so all existing ``from organs.D_Immunity.organs.immunity_guard
import <CONST>`` statements continue to work unchanged.
"""


from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# ===========================================================================
# Threat level response actions
# ===========================================================================
THREAT_RESPONSES: dict[int, str] = {
    5: "KILL",  # 立即终止进程
    4: "BLOCK",  # 阻止操作但不终止
    3: "WARN",  # 记录警告，条件拦截
    2: "LOG",  # 仅记录，不拦截
    1: "LOG",
    0: "ALLOW",
}

# SACRED paths (write-protected)
SACRED_PATHS: list[str] = [
    "Z-Spore/dna/",
    "Z-Core/L0-Genome/",
    ".agent/workflows/multi_agent_synergy_protocol.md",
]

# Whitelist default — hardcoded; may be overridden by DB at runtime
_DEFAULT_WHITELIST: dict[str, list[str]] = {
    "@Prime": ["subprocess.Popen", "os.system", "socket.connect"],
    "@Keeper": ["socket.connect"],
}

# ===========================================================================
# Threat level threshold constants — single source of truth for all TL logic
# ===========================================================================
# Audit hook trigger thresholds (events per sliding window)
_TL5_ESCALATION_COUNT: int = 1  # Single TL5 event triggers Safe Mode immediately
_TL4_ESCALATION_COUNT: int = 2  # 2 TL4 events within window trigger Safe Mode
_TL3_ESCALATION_COUNT: int = 5  # 5 TL3 events within window trigger Safe Mode

# Dynamic penalty thresholds (violations within _violation_window_s = 300s)
_FREEZE_THRESHOLD: int = 3  # 3 violations in 5 min → freeze agent
_AUTO_HEAL_THRESHOLD: int = 5  # 5 violations in 5 min + code event → auto-heal

# Threat level boundary sentinels used in respond_to_threat / log_threat
_TL_FATAL: int = 4  # threat_level >= _TL_FATAL → action = PENALTY_REQUIRED
_TL_WARN: int = 2  # threat_level >= _TL_WARN  → action = WARNED
_TL_DYNAMIC: int = 3  # threat_level >= _TL_DYNAMIC → apply dynamic strategy

# ===========================================================================
# BOS Protocol Headers (Immunity & Execution)
# ===========================================================================
X_BOS_IMMUNITY_SHIELD = "X-BOS-Immunity-Shield"
"""Response header indicating an immunity action (e.g., QUARANTINED)."""

X_BOS_DEPTH = "X-BOS-Depth"
"""Request/Response header indicating the current recursion depth of a trace."""

SHIELD_QUARANTINED = "QUARANTINED"
"""Value for X-BOS-Immunity-Shield when a trace is isolated."""

# ===========================================================================
# Module-level path constants — unified via ProjectPaths
# =========================================================================++
_IMMUNITY_DATA_DIR = Path(str(ProjectPaths.DB_ORGANS)) / "immunity"
"""D-Immunity 数据目录路径（统一使用 ProjectPaths）。"""

_BOS_AUDIT_DB_DEFAULT = str(ProjectPaths.get_db_path("immunity", "audit_log.db"))
"""审计日志 SQLite 数据库默认路径（可被 BOS_AUDIT_DB 环境变量覆盖）。"""

_BOS_QUARANTINE_DIR_DEFAULT = str(_IMMUNITY_DATA_DIR / "quarantine")
"""隔离区目录默认路径（可被 BOS_QUARANTINE_DIR 环境变量覆盖）。"""

_BOS_FROZEN_AGENTS_DB = str(_IMMUNITY_DATA_DIR / "frozen_agents.db")
"""冻结 Agent 记录数据库路径（使用 ProjectPaths 统一路径）。"""

_BOS_SAFE_MODE_FLAG = str(_IMMUNITY_DATA_DIR / "safe_mode.flag")
"""Safe Mode 状态标志文件路径，供跨进程感知。"""
