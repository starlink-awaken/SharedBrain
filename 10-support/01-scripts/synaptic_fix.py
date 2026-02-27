"""
Synaptic Fix (Metadata Normalization)
Description: Resets corrupted Owner fields and standardizes YAML headers across the system.
"""
import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

def fix_metadata():
    print("[SynapticFix] Resetting corrupted metadata headers...")
    count = 0
    for root, _, files in os.walk(ROOT_DIR):
        if any(x in root for x in [".git", "node_modules", "99-backup"]):
            continue
        for file in files:
            if not file.endswith(".md"):
                continue
            path = Path(root) / file
            try:
                content = path.read_text(encoding='utf-8')
                if "Owner:" in content:
                    # HEAL: Regex to strip recursive quoting and unify to '@Prime' or specific workers
                    # Handles: '@'Prime'-'-', ''@'Prime', etc.
                    new_content = re.sub(r"Owner:\s*['\"]+@['\"]*Prime['\"]*.*", "Owner: '@Prime'", content)
                    new_content = re.sub(r"Owner:\s*['\"]+@['\"]*Worker-Antigravity['\"]*.*", "Owner: '@Worker-Antigravity'", new_content)

                    if new_content != content:
                        path.write_text(new_content, encoding='utf-8')
                        count += 1
            except Exception:
                continue
    print(f"[SynapticFix] Normalized {count} headers.")

if __name__ == "__main__":
    fix_metadata()
