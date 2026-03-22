# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---
"""Thin shim — re-exports ContextCompressor from Z-Spore engine layer."""

from __future__ import annotations

from nucleus.Z_Spore.engine.context_compressor import ContextCompressor  # noqa: F401

__all__ = ["ContextCompressor"]
