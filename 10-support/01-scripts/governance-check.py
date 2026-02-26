#!/usr/bin/env python3
"""
governance-check.py — Backward-compatible wrapper

Phase 3 (RFC-governance-unification-20260226): This script has been merged into
governance_check.py (underscore). This file is now a thin wrapper that delegates
all execution to the unified governance_check.py.

Retained for:
- Backward compatibility with any scripts that invoke governance-check.py directly
- Consistent behavior for existing CI/workflow references

Original checks now covered by governance_check.py's check_compliance() function:
  - Authority field validation
  - Meta-mechanism reference enforcement
  - Contract section rules (_contract.md)
"""

import subprocess
import sys
from pathlib import Path

_UNIFIED_SCRIPT = Path(__file__).parent / "governance_check.py"


def main() -> int:
    """Delegate to unified governance_check.py."""
    result = subprocess.run(
        [sys.executable, str(_UNIFIED_SCRIPT)] + sys.argv[1:],
        check=False,
    )
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
