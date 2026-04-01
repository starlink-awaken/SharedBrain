"""ISecurity facade re-export from nucleus.Z_Spore.interfaces."""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces import ISecurity as ISecurity

__all__ = ["ISecurity"]
