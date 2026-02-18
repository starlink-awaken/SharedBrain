"""
External Bridge (Hive-Link Gateway)
Location: 08-infrastructure/02-systems/hive/external_bridge.py
Description: Dispatches internal signals to external APIs/Interfaces.
"""

from pathlib import Path
from typing import Dict, Any
import sys
import os

# Robust path detection
current_path = Path(__file__).resolve()
for parent in current_path.parents:
    if parent.name == "SharedBrain":
        ROOT_DIR = parent; break
else:
    ROOT_DIR = current_path.parents[3]

sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/zeroclaw"))

try:
    from driver import ZeroClawDriver
except ImportError:
    ZeroClawDriver = None

class ExternalBridge:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.driver = ZeroClawDriver(root_dir) if ZeroClawDriver else None

    def dispatch(self, signal: Dict[str, Any]):
        """Map internal signals to external actions."""
        topic = signal.get("topic")
        payload = signal.get("payload", {})

        if topic == "PULSE_START":
            if self.driver:
                self.driver.trigger_physical_action("LED_SIGNAL", {"state": "PULSING"})
        
        if topic == "PULSE_COMPLETE":
            if self.driver:
                self.driver.trigger_physical_action("LED_SIGNAL", {"state": "STABLE"})

if __name__ == "__main__":
    bridge = ExternalBridge(ROOT_DIR)
    bridge.dispatch({"topic": "PULSE_START"})
