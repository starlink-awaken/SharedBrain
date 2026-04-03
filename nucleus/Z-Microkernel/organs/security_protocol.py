# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical microkernel facade for the ISecurity contract."""

from __future__ import annotations

from nucleus.Z_Spore.interfaces.facade import (
    ISecurity as ISecurity,  # ARCH-DEBT(TRK-BOS-URI): 暂通过直接 import，待 bos://kernel/security/interface 就绪后迁移
)

__all__ = ["ISecurity"]
