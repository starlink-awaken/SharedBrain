from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Layer: L3-Immunity
Summary: Tests for named threat constants and ImmunityGuard threshold configuration.
         Validates the KISS improvement: single source of truth for all TL magic numbers.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Threat Constants ≡ Test
# 内涵 ≝ {Test, Threat, Constants}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestThreatConstants)}
# 功能 ⊢ {Test_Threat, Threat_Constants, Constants_Init}
# =============================================================================
import pytest


@pytest.fixture(autouse=True)
def _set_bos_test_mode(monkeypatch):
    monkeypatch.setenv("BOS_TEST_MODE", "1")

from organs.D_Immunity.organs.immunity_guard import (
    _AUTO_HEAL_THRESHOLD,
    _FREEZE_THRESHOLD,
    _TL3_ESCALATION_COUNT,
    _TL4_ESCALATION_COUNT,
    _TL5_ESCALATION_COUNT,
    _TL_DYNAMIC,
    _TL_FATAL,
    _TL_WARN,
    ImmunityGuard,
)

# ---------------------------------------------------------------------------
# Module-level constant value tests
# ---------------------------------------------------------------------------


def test_tl5_escalation_count_is_one():
    """Single TL5 event must trigger Safe Mode immediately."""
    assert _TL5_ESCALATION_COUNT == 1


def test_tl4_escalation_count_is_two():
    """Two TL4 events should trigger Safe Mode."""
    assert _TL4_ESCALATION_COUNT == 2


def test_tl3_escalation_count_is_five():
    """Five TL3 events should trigger Safe Mode."""
    assert _TL3_ESCALATION_COUNT == 5


def test_freeze_threshold_is_three():
    """Three violations in 5 min should freeze an agent."""
    assert _FREEZE_THRESHOLD == 3


def test_auto_heal_threshold_is_five():
    """Five violations in 5 min should trigger auto-heal."""
    assert _AUTO_HEAL_THRESHOLD == 5


def test_tl_fatal_boundary():
    """_TL_FATAL marks the boundary for PENALTY_REQUIRED action."""
    assert _TL_FATAL == 4


def test_tl_warn_boundary():
    """_TL_WARN marks the boundary for WARNED action."""
    assert _TL_WARN == 2


def test_tl_dynamic_boundary():
    """_TL_DYNAMIC marks when dynamic penalty strategy activates."""
    assert _TL_DYNAMIC == 3


def test_escalation_ordering_tl5_gt_tl4_gt_tl3():
    """TL5 threshold < TL4 < TL3 (stricter TLs need fewer events)."""
    assert _TL5_ESCALATION_COUNT <= _TL4_ESCALATION_COUNT <= _TL3_ESCALATION_COUNT


def test_auto_heal_gt_freeze():
    """Auto-heal requires more violations than a simple freeze."""
    assert _AUTO_HEAL_THRESHOLD >= _FREEZE_THRESHOLD


# ---------------------------------------------------------------------------
# Class-level threshold sync tests
# ---------------------------------------------------------------------------


def test_class_tl_escalation_threshold_uses_constants():
    """ImmunityGuard._tl_escalation_threshold must reference the module constants."""
    th = ImmunityGuard._tl_escalation_threshold
    assert th[5] == _TL5_ESCALATION_COUNT
    assert th[4] == _TL4_ESCALATION_COUNT
    assert th[3] == _TL3_ESCALATION_COUNT


def test_class_freeze_threshold_uses_constant():
    """ImmunityGuard._freeze_threshold must equal _FREEZE_THRESHOLD."""
    assert ImmunityGuard._freeze_threshold == _FREEZE_THRESHOLD


def test_class_auto_heal_threshold_uses_constant():
    """ImmunityGuard._auto_heal_threshold must equal _AUTO_HEAL_THRESHOLD."""
    assert ImmunityGuard._auto_heal_threshold == _AUTO_HEAL_THRESHOLD


# ---------------------------------------------------------------------------
# THREAT_RESPONSES mapping completeness tests
# ---------------------------------------------------------------------------


def test_threat_responses_covers_all_levels():
    """THREAT_RESPONSES must have entries for TL 0-5."""
    from organs.D_Immunity.organs.immunity_guard import THREAT_RESPONSES

    for level in range(6):
        assert level in THREAT_RESPONSES, f"THREAT_RESPONSES missing TL{level}"


def test_threat_response_tl5_is_kill():
    from organs.D_Immunity.organs.immunity_guard import THREAT_RESPONSES

    assert THREAT_RESPONSES[5] == "KILL"


def test_threat_response_tl4_is_block():
    from organs.D_Immunity.organs.immunity_guard import THREAT_RESPONSES

    assert THREAT_RESPONSES[4] == "BLOCK"


def test_threat_response_tl0_is_allow():
    from organs.D_Immunity.organs.immunity_guard import THREAT_RESPONSES

    assert THREAT_RESPONSES[0] == "ALLOW"


def test_sacred_paths_non_empty():
    """SACRED_PATHS must protect at least the DNA and Genome paths."""
    from organs.D_Immunity.organs.immunity_guard import SACRED_PATHS

    assert len(SACRED_PATHS) > 0
    dna_protected = any("dna" in p.lower() or "genome" in p.lower() for p in SACRED_PATHS)
    assert dna_protected, "DNA/Genome paths must be in SACRED_PATHS"


def test_whitelist_has_prime_agent():
    """@Prime must be in the *default* whitelist (WHITELIST may be runtime-modified)."""
    from organs.D_Immunity.organs.immunity_guard import _DEFAULT_WHITELIST

    assert "@Prime" in _DEFAULT_WHITELIST


def test_immunity_protocol_headers():
    """Verify standard BOS protocol headers are defined."""
    from organs.D_Immunity.organs.immunity_guard_constants import (
        SHIELD_QUARANTINED,
        X_BOS_DEPTH,
        X_BOS_IMMUNITY_SHIELD,
    )

    assert X_BOS_IMMUNITY_SHIELD == "X-BOS-Immunity-Shield"
    assert X_BOS_DEPTH == "X-BOS-Depth"
    assert SHIELD_QUARANTINED == "QUARANTINED"
