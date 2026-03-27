# ---
# domain: Z-Spore
# layer: nucleus
# status: active
# ---
"""Thin shim — sanctioned Z-Spore facade for BOS trace context propagation."""

from __future__ import annotations

from nucleus.interfaces.bos_uri import _TRACE_CONTEXT as _TRACE_CONTEXT

__all__ = ["_TRACE_CONTEXT"]
