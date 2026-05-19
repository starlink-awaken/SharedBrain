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
# Test Shield Integrity ≡ Test
# 内涵 ≝ {Test, Shield, Integrity}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestShieldIntegrity)}
# 功能 ⊢ {Test_Shield, Shield_Integrity, Integrity_Init}
# =============================================================================

from unittest.mock import MagicMock, patch

import pytest

from nucleus.Z_Microkernel.syscall.sovereign_shield import get_sovereign_shield


@pytest.mark.asyncio
async def test_shield_verify_code_integrity():
    """Verify that SovereignShield can use the sanitizer to check code."""
    shield = get_sovereign_shield()

    # We expect this method to be implemented in Phase 2
    if not hasattr(shield, "verify_code_integrity"):
        pytest.fail("SovereignShield is missing 'verify_code_integrity' method.")

    safe_code = "x = 1"
    evil_code = "eval('1+1')"

    assert shield.verify_code_integrity(safe_code) is True
    assert shield.verify_code_integrity(evil_code) is False

@pytest.mark.asyncio
async def test_hotloader_integrates_shield_verification():
    """Verify that HotLoader calls SovereignShield before reloading."""
    from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader

    loader = HotLoader()
    mock_shield = MagicMock()
    mock_shield.verify_code_integrity.return_value = False

    with patch.dict("sys.modules", {"some_mod": MagicMock()}):
        with patch("nucleus.Z_Microkernel.syscall.sovereign_shield.get_sovereign_shield", return_value=mock_shield):
            # Mock other dependencies of safe_reload
            with patch("importlib.util.find_spec") as mock_spec, \
                 patch("builtins.open", MagicMock()) as mock_open:

                mock_spec.return_value = MagicMock(origin="some_file.py")
                mock_open.return_value.__enter__.return_value.read.return_value = "x = 1"

                result = await loader.safe_reload("some_mod")

                assert result is None # Should fail because shield blocked it
                assert mock_shield.verify_code_integrity.called
