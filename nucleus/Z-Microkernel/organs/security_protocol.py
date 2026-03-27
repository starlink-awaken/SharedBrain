# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical microkernel facade for the ISecurity contract."""

from __future__ import annotations

from nucleus.interfaces import ISecurity as ISecurity

__all__ = ["ISecurity"]
