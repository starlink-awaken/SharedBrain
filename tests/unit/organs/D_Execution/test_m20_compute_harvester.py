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
# Test M20 Compute Harvester ≡ Test
# 内涵 ≝ {Test, M20, Compute, Harvester}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM20ComputeHarvester)}
# 功能 ⊢ {Test_M20, M20_Compute, Compute_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from tests.unit.organs._compat_loader import load_dash_named_test_module

__test__ = False

load_dash_named_test_module(__file__, "D-Execution", "test_m20_compute_harvester.py")
