from __future__ import annotations

"""
---
Type: CompatibilityShim
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L2
Summary: Legacy top-level arbitrator import shim for historical microkernel tests.
Tags:
  - compatibility
  - tests
  - execution
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from organs.D_Execution.organs.arbitrator import ConflictArbitrator

__all__ = ["ConflictArbitrator"]
