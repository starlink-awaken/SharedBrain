"""Command registry for the SharedBrain CLI bridge.

Usage::

    from commands import get_dispatcher

    dispatcher = get_dispatcher()
    handler = dispatcher.get(cmd)
    if handler:
        result = handler(args, ctx)
        print(result)

Handler signature::

    def handler(args: list[str], ctx: dict) -> str:
        ...

``ctx`` keys
~~~~~~~~~~~~
- ``bridge``  – SharedBrainInterface instance
- ``argv``    – full sys.argv list (needed for flag inspection, e.g. --all)
- ``root``    – ROOT_DIR Path object
- ``C_GREEN`` / ``C_RED`` / ``C_RESET`` – ANSI colour constants
"""

from .ai import AI_COMMANDS
from .dev import DEV_COMMANDS
from .governance import GOVERNANCE_COMMANDS
from .memory import MEMORY_COMMANDS
from .system import SYSTEM_COMMANDS
from .tasks import TASKS_COMMANDS

__all__ = ["get_dispatcher"]


def get_dispatcher() -> dict:
    """Return a flat dict mapping every command alias to its handler."""
    registry: dict = {}
    for mapping in (
        MEMORY_COMMANDS,
        SYSTEM_COMMANDS,
        DEV_COMMANDS,
        AI_COMMANDS,
        GOVERNANCE_COMMANDS,
        TASKS_COMMANDS,
    ):
        registry.update(mapping)
    return registry
