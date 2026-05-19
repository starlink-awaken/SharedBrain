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
# Test Datetime Utcnow Hygiene ≡ Test
# 内涵 ≝ {Test, Datetime, Utcnow, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDatetimeUtcnowHygiene)}
# 功能 ⊢ {Test_Datetime, Datetime_Utcnow, Utcnow_Init}
# =============================================================================

# ---
# domain: D-Logos
# layer: test
# status: active
# ---

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

TARGETS = (
    "nucleus/Z-Spore/archetypes/organs/causality_resonance_engine.py",
    "organs/D_Cloud/organs/billing/models.py",
    "organs/D_Gateway/organs/auth_models.py",
    "tests/unit/cloud/test_billing.py",
    "tests/unit/cloud/test_gateway.py",
)


def test_target_paths_do_not_use_datetime_utcnow() -> None:
    offenders: list[str] = []
    for relative_path in TARGETS:
        content = (ROOT / relative_path).read_text(encoding="utf-8")
        if "datetime.utcnow" in content:
            offenders.append(relative_path)

    assert offenders == [], f"datetime.utcnow() still present in: {offenders}"
