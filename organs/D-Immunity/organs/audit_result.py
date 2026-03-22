from __future__ import annotations

import logging
from dataclasses import dataclass

"""
---
Type: Organ
Status: stable
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: Audit result data structures for the D-Immunity organ.
Tags:
- immunity
Authority: organs/D-Immunity/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

_log = logging.getLogger(__name__)


@dataclass
class AuditResult:
    is_valid: bool
    error_msg: str
    layer: str

    def __str__(self) -> str:
        if self.is_valid:
            return f"✅ [{self.layer}] 语法检查通过"
        else:
            return f"❌ [{self.layer}] {self.error_msg}"
