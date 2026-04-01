"""Z-Spore interfaces facade — re-export from Z-Microkernel.interfaces."""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.Z_Microkernel.interfaces import IOrgan as IOrgan

__all__ = ["IOrgan"]
