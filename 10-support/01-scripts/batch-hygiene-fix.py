import os
import re
import yaml
from pathlib import Path

# Define the 10 Pillars mapping for frontmatter
PILLAR_MAP = {
    "00-origin": {"Layer": "L-2", "SemanticLayer": "00-origin"},
    "01-philosophy": {"Layer": "L-1", "SemanticLayer": "01-philosophy"},
    "02-heaven": {"Layer": "L0", "SemanticLayer": "02-heaven"},
    "03-vision": {"Layer": "L1", "SemanticLayer": "03-vision"},
    "04-governance": {"Layer": "L2", "SemanticLayer": "04-governance"},
    "05-actors": {"Layer": "L3", "SemanticLayer": "05-actors"},
    "06-context": {"Layer": "L3", "SemanticLayer": "06-context"},
    "07-memory": {"Layer": "L4", "SemanticLayer": "07-memory"},
    "08-infrastructure": {"Layer": "L4", "SemanticLayer": "08-infrastructure"},
    "09-output": {"Layer": "L4", "SemanticLayer": "09-output"},
    "10-support": {"Layer": "L4", "SemanticLayer": "10-support"},
}


def to_kebab(name):
    # Convert CamelCase or snake_case to kebab-case
    s1 = re.sub("(.)([A-Z][a-z]+)", r"\1-\2", name)
    s2 = re.sub("([a-z0-9])([A-Z])", r"\1-\2", s1).lower()
    return s2.replace("_", "-").replace("--", "-")


def fix_file(path: Path):
    # 1. Fix Naming
    new_name = to_kebab(path.stem) + path.suffix
    if path.name.startswith("@") or path.name.startswith("."):
        new_name = path.name  # Skip special files

    new_path = path.parent / new_name
    if path != new_path:
        print(f"  [Rename] {path} -> {new_path}")
        os.rename(path, new_path)
        path = new_path

    # 2. Fix Frontmatter (Markdown only)
    if path.suffix == ".md":
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            if not content.startswith("---"):
                # Find pillar
                pillar = "unknown"
                for p in PILLAR_MAP:
                    if p in str(path):
                        pillar = p
                        break

                meta = PILLAR_MAP.get(pillar, {"Layer": "Unknown", "SemanticLayer": "Unknown"})
                frontmatter = f"""---
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: '2026-02-16'
Layer: {meta["Layer"]}
SemanticLayer: {meta["SemanticLayer"]}
Type: Knowledge
---

"""
                with open(path, "w", encoding="utf-8") as f:
                    f.write(frontmatter + content)
                print(f"  [Metadata] Added frontmatter to {path}")
        except Exception as e:
            print(f"  [Error] Failed to fix {path}: {e}")


def run_batch_fix():
    print("🧹 Starting SharedBrain Batch Hygiene Fix...")
    targets = [
        "03-vision",
        "04-governance",
        "05-actors",
        "06-context",
        "07-memory",
        "08-infrastructure",
        "09-output",
        "10-support",
    ]

    ignore_list = [
        ".git",
        ".venv",
        "node_modules",
        "__pycache__",
        ".brain",
        ".claude",
        ".obsidian",
        "archive",
    ]

    for target in targets:
        target_path = Path(target)
        if not target_path.exists():
            continue

        print(f"\nProcessing {target}...")
        for root, dirs, files in os.walk(target):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if d.lower() not in ignore_list]

            for file in files:
                if file.startswith("."):
                    continue
                fix_file(Path(root) / file)


if __name__ == "__main__":
    run_batch_fix()
