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
# Test Engine Test Layout ≡ Test
# 内涵 ≝ {Test, Engine, Test, Layout}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestEngineTestLayout)}
# 功能 ⊢ {Test_Engine, Engine_Test, Test_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from pathlib import Path


def test_engine_tests_do_not_define_nested_package_marker() -> None:
    engine_init = Path(__file__).with_name("engine") / "__init__.py"
    assert not engine_init.exists()
