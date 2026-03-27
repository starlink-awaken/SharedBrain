# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical microkernel facade for the ISecurity contract."""

from __future__ import annotations

from nucleus.interfaces.facade import ISecurity as ISecurity  # TODO(ARCH): migrate to BOS-URI

__all__ = ["ISecurity"]
