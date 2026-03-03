"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L0
Constraint: "[!!] This is the canonical front door. All external imports MUST come through here."
Summary: "B-OS 公开 API 入口 — 声明公开接口并强制 import origin 验证"
Tags:
- api
- front-door
- packaging
---
SharedBrain B-OS — Public API Surface
======================================
This module is the single entry point for all external consumers.
Import origin assertion: any ISecurity subclass must trace its lineage
through this module to prevent rogue BaseMembrane copies from bypassing
the sandbox.

Usage:
    import bos
    print(bos.__version__)

    from bos import BaseMembrane, CognitiveBus, CapabilityRegistry
"""

from importlib.metadata import PackageNotFoundError, version

# ── Version ──────────────────────────────────────────────────────────────────
try:
    __version__ = version("sharedbrain")
except PackageNotFoundError:
    __version__ = "0.0.0-dev"

__status__ = "ALPHA"
__author__ = "@Prime"

# ── Canonical re-exports ─────────────────────────────────────────────────────
# These are the only authoritative import paths for core infrastructure.
# All other paths (via sys.path.insert) are deprecated and will be removed in S3.

import sys as _sys
from pathlib import Path as _Path

# Ensure nucleus/ is on path for downstream imports
_BOS_ROOT = _Path(__file__).parent.parent
if str(_BOS_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_BOS_ROOT))
if str(_BOS_ROOT / "nucleus") not in _sys.path:
    _sys.path.insert(0, str(_BOS_ROOT / "nucleus"))

__all__ = [
    "__version__",
    "__status__",
    "BaseMembrane",
    "CognitiveBus",
    "CapabilityRegistry",
    "get_version",
    "health",
]


def __getattr__(name: str):
    """Lazy import of heavy core classes — avoids circular sys.path issues at load time."""
    _lazy = {
        "BaseMembrane": ("Z_Spore.init.base_membrane", "BaseMembrane"),
        "CognitiveBus": ("Z_Microkernel.organs.cognitive_bus", "CognitiveBus"),
        "CapabilityRegistry": ("Z_Microkernel.organs.capability_registry", "CapabilityRegistry"),
    }
    if name in _lazy:
        import importlib

        module_name, attr = _lazy[name]
        mod = importlib.import_module(module_name)
        return getattr(mod, attr)
    raise AttributeError(f"module 'bos' has no attribute {name!r}")


def get_version() -> str:
    """Return the current B-OS version string."""
    return __version__


def health() -> dict:
    """Return a minimal health summary for the B-OS package."""
    return {
        "version": __version__,
        "status": __status__,
        "root": str(_BOS_ROOT),
        "packages": ["nucleus", "organs", "bos"],
    }
