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
# Test Cli ≡ Test
# 内涵 ≝ {Test, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCli)}
# 功能 ⊢ {Test_Cli, Init_Test, Validate_Cli}
# =============================================================================

# ---
# domain: ui
# layer: unit test
# status: active
# ---
"""
Compatibility tests for the legacy root UI CLI wrapper.
"""


from organs.D_KnowledgeIntegration.ui import cli as knowledge_cli
from ui import cli as legacy_cli


def test_legacy_wrapper_reexports_canonical_main() -> None:
    assert legacy_cli.main is knowledge_cli.main
