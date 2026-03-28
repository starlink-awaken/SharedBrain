"""IOrgan facade re-export from nucleus.Z_Spore.interfaces."""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

__all__ = ["IOrgan"]
