# ---
# domain: Z-Spore
# layer: nucleus
# status: active
# ---
"""Thin shim — sanctioned Z-Spore facade for the IOrgan lifecycle contract."""

from __future__ import annotations

from nucleus.interfaces.facade import IOrgan as IOrgan  # TODO(ARCH): migrate to BOS-URI

__all__ = ["IOrgan"]
