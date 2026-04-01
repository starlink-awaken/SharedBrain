# ---
# domain: Z-Spore
# layer: nucleus
# status: active
# ---
"""Thin shim — sanctioned Z-Spore facade for the IOrgan lifecycle contract."""

from __future__ import annotations

from ..interfaces.facade import IOrgan as IOrgan  # Migrated to relative import (Phase 4)

__all__ = ["IOrgan"]
