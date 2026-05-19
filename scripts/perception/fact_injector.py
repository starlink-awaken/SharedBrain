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
# Fact Injector ≡ Module
# 内涵 ≝ {Fact, Injector}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, FactInjector)}
# 功能 ⊢ {Fact_Injector, Init_Fact, Validate_Injector}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.perception.fact_injector`."""

from workflows.perception.fact_injector import DB_PATH, inject_facts

__all__ = ["DB_PATH", "inject_facts"]
