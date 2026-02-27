# Economy subsystem — RFC-018
# Re-export from governance/economy.py for backward compatibility

import sys
from pathlib import Path

# Add parent directory to path for imports
_parent = Path(__file__).parent.parent
if str(_parent) not in sys.path:
    sys.path.insert(0, str(_parent))

try:
    from governance.economy import (
        NectarLedger,
        ReputationManager,
        ResonanceBucket,
        UtilityScoringEngine,
        WelfareManager,
        InflationStabilizer,
    )

    __all__ = [
        "NectarLedger",
        "ReputationManager",
        "ResonanceBucket",
        "UtilityScoringEngine",
        "WelfareManager",
        "InflationStabilizer",
    ]
except ImportError as e:
    # Fallback for when economy.py is not available
    __all__ = []
