import os
import json
import shutil
from pathlib import Path
from typing import List, Dict

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
REGISTRY_DIR = ROOT_DIR / "08-infrastructure/02-systems/skillforge/registry/community"

SOURCES = [
    Path("/Users/xiamingxing/Workspace/Skills-Marketplace"),
    Path("/Users/xiamingxing/Workspace/Local-Skills"),
    Path("/Users/xiamingxing/Workspace/Local-Skills/Unified-Workflow-Hub"),
]


class MarketplaceImporter:
    def __init__(self):
        REGISTRY_DIR.mkdir(parents=True, exist_ok=True)

    def sync_all(self):
        for source_dir in SOURCES:
            print(f"🚀 Starting Marketplace Sync from {source_dir}")
            if not source_dir.exists():
                print(f"[Importer] Warning: Source dir {source_dir} not found.")
                continue

            for skill_path in source_dir.rglob("*.md"):
                if (
                    any(x in skill_path.name.upper() for x in ["SKILL", "TOOL", "PROMPT", "AGENT"])
                    and "README" not in skill_path.name
                ):
                    if ".git" in str(skill_path):
                        continue
                    self._import_skill(skill_path)

    def _import_skill(self, source_path: Path):
        print(f"  -> Importing: {source_path.name}")
        try:
            content = source_path.read_text(encoding="utf-8")
            skill_id = source_path.stem.lower().replace(" ", "-")

            skill_def = {
                "id": skill_id,
                "name": source_path.stem,
                "version": "1.0.0",
                "description": content.split("\n")[0].replace("#", "").strip(),
                "spec": {
                    "runtime": "Markdown/Skill",
                    "path": str(source_path),
                    "provides_capability": "external-skill",
                },
            }

            target_path = REGISTRY_DIR / f"{skill_id}.json"
            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(skill_def, f, indent=2)
        except Exception as e:
            print(f"  [Error] Failed to import {source_path}: {e}")


if __name__ == "__main__":
    importer = MarketplaceImporter()
    importer.sync_all()
