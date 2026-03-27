"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3-Organs
Summary: "Python import alias for the D-Voice organ."
Authority: AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

_physical_root = Path(__file__).resolve().parents[1] / "D-Voice"
_physical_root_str = str(_physical_root)

if _physical_root.exists() and _physical_root_str not in __path__:
    __path__.append(_physical_root_str)
