"""
---
Type: Module
Status: ACTIVE
Version: 1.2.0
Owner: "@Prime"
Layer: L1
Summary: Backward-compatible shim for ProjectPaths, delegating to L0 Z-Spore.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

from __future__ import annotations

# Delegate to the new L0 location to resolve layer violations
from nucleus.Z_Spore.init.paths import ProjectPaths as ProjectPaths
