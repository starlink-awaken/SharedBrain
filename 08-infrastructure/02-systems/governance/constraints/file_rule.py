import os
from pathlib import Path
from typing import Dict, Any


class FileRuleEngine:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)

    def validate_access(self, filepath: str, actor_layer: int) -> bool:
        if filepath.startswith("02-heaven") or filepath.startswith("00-origin"):
            return actor_layer <= 1
        return True

    def validate_integrity(self, filepath: str) -> bool:
        path = Path(filepath)
        if path.name.startswith(".") and path.name not in [".layermap.yaml", ".gitignore"]:
            return False
        return True
