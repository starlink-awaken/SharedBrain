"""Thin shim — delegates to bos_daemon.swarm.

The canonical swarm worker bootstrap now lives at ``bos_daemon/swarm.py``.
This file is kept for backward compatibility.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bos_daemon.swarm import start_swarm_standby_workers  # noqa: F401

