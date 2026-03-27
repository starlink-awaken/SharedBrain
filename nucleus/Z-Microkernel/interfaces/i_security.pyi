"""ISecurity facade re-export from nucleus.interfaces."""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.interfaces import ISecurity as ISecurity

__all__ = ["ISecurity"]
