from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metrics ≡ Module
# 内涵 ≝ {Metrics}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Metrics)}
# 功能 ⊢ {Init_Metrics, Execute_Metrics, Validate_Metrics}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
# Re-export stub: canonical import path for metrics registry

from nucleus.Z_Spore.engine.metrics import (
    Counter,
    Gauge,
    Histogram,
    MetricSnapshot,
    MetricsRegistry,
    get_registry,
)

__all__ = [
    "Counter",
    "Gauge",
    "Histogram",
    "MetricSnapshot",
    "MetricsRegistry",
    "get_registry",
]
