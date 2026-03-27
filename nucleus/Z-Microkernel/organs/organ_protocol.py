# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical microkernel facade for the IOrgan lifecycle contract."""

from __future__ import annotations

from nucleus.Z_Spore.init.organ_protocol import IOrgan as IOrgan

__all__ = ["IOrgan"]
