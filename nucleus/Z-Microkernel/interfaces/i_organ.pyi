"""IOrgan facade re-export from nucleus.interfaces."""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.interfaces import IOrgan as IOrgan

__all__ = ["IOrgan"]
