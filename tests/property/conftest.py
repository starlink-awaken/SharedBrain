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
# Conftest ≡ Test
# 内涵 ≝ {Conftest}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Conftest)}
# 功能 ⊢ {Init_Conftest, Execute_Conftest, Validate_Conftest}
# =============================================================================

"""
---
Type: TestConfiguration
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Test
Summary: "Hypothesis configuration for property-based testing"
---

Property-Based Testing Configuration
====================================

This module configures Hypothesis for property-based testing of the
Meta-Protocol Engine. It defines test profiles and shared fixtures.
"""

from hypothesis import settings

# Register the meta_protocol profile for property-based tests
settings.register_profile(
    "meta_protocol",
    max_examples=100,
    deadline=None,  # No deadline for complex property tests
    print_blob=True,  # Print failing examples for debugging
)

# Use the meta_protocol profile by default
settings.load_profile("meta_protocol")
