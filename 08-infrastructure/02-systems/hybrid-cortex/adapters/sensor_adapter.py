import os
import sys
import json
from typing import Dict, Any, Optional

# Add Argus to path
cortex_dir = os.path.dirname(os.path.abspath(__file__))
argus_dir = os.path.abspath(os.path.join(cortex_dir, "../argus"))
if argus_dir not in sys.path:
    sys.path.append(argus_dir)

try:
    from main import Argus

    HAS_ARGUS = True
except ImportError:
    HAS_ARGUS = False
    print("Argus module not found. Sensor capabilities disabled.")


class SensorAdapter:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.argus = None
        if HAS_ARGUS:
            self.argus = Argus(self.config)

    def acquire_knowledge(self, target: str, sensor_type: str = "web") -> str:
        if not self.argus:
            return (
                f"Error: Argus sensor layer not available. Cannot acquire knowledge from {target}."
            )

        try:
            result = self.argus.observe(target, sensor_type)
            return f"Acquired from {target}:\n\n{result.get('normalized', '')}"
        except Exception as e:
            return f"Error acquiring knowledge: {str(e)}"
