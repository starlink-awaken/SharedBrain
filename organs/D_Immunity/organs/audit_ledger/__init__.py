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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
"""
---
Type: Module
Status: ACTIVE
Layer: L3
---

Backward-compatible re-export surface for ``organs.D_Immunity.organs.audit_ledger``.

All public names that were previously importable from the single-file module
remain importable from the same path after the subpackage refactor.
"""

from .ledger import AuditLedger
from .models import (
    _AUDIT_QUEUE_FLUSH_THRESHOLD as _AUDIT_QUEUE_FLUSH_THRESHOLD,
)
from .models import AUDIT_SIGNING_KEY as AUDIT_SIGNING_KEY
from .models import (
    AuditRecord,
    VerificationResult,
)

__all__ = ["AuditLedger", "AuditRecord", "VerificationResult"]
