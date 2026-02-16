from typing import List, Dict, Any
import sys
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
SYSTEMS_DIR = os.path.join(ROOT_DIR, "08-infrastructure/02-systems")
if SYSTEMS_DIR not in sys.path:
    sys.path.append(SYSTEMS_DIR)

try:
    from mnemosyne.mnemosyne import Mnemosyne
except ImportError:
    Mnemosyne = None


class MemoryBridge:
    def __init__(self, root_dir: str = None):
        self.root_dir = root_dir or ROOT_DIR
        if Mnemosyne:
            self.mnemosyne = Mnemosyne(self.root_dir)
        else:
            self.mnemosyne = None
            print("[MemoryBridge] Warning: Mnemosyne not found. Using mock memory.")

    def retrieve(self, query: str, limit: int = 5) -> List[str]:
        if self.mnemosyne:
            return self.mnemosyne.retrieve(query, limit)
        else:
            return [f"Mock memory for: {query}"]

    def store(self, content: str, metadata: Dict[str, Any] = None):
        if self.mnemosyne:
            self.mnemosyne.store(content, metadata)
        else:
            print(f"[MemoryBridge] Mock stored: {content[:50]}...")
