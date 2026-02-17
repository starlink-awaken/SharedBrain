#!/usr/bin/env python3
"""
LPP Promote — Layer Promotion Protocol Tool (MVP)

Promotes a file from a lower layer (e.g., L4) to a higher layer (e.g., L2),
updating metadata and logging the promotion.

Usage:
    python lpp_promote.py <file_path> <target_layer>

Example:
    python lpp_promote.py 10-support/03-templates/my-template.md L2

Authority: RFC-INTEGRATION-EXECUTION
Version: 0.1.0 (MVP)
Author: @Worker-GLM
"""

import sys
import shutil
import re
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

LAYER_DIRS = {
    "L0": "02-heaven",
    "L1": "03-vision",
    "L2": "04-governance",
    "L3": "05-actors",
    "L4": "10-support",
}


def promote_file(file_path, target_layer):
    src_path = ROOT_DIR / file_path
    if not src_path.exists():
        print(f"❌ File not found: {file_path}")
        return False

    if target_layer not in LAYER_DIRS:
        print(f"❌ Invalid target layer: {target_layer}")
        return False

    target_dir_name = LAYER_DIRS[target_layer]
    target_dir = ROOT_DIR / target_dir_name

    if "protocol" in src_path.name:
        target_dir = target_dir / "03-protocols"
    elif "standard" in src_path.name:
        target_dir = target_dir / "02-standards"

    target_dir.mkdir(parents=True, exist_ok=True)
    dest_path = target_dir / src_path.name

    print(f"🚀 Promoting {src_path.name} to {target_layer}...")
    print(f"   Source: {src_path}")
    print(f"   Target: {dest_path}")

    shutil.copy2(src_path, dest_path)

    content = dest_path.read_text(encoding="utf-8")
    content = re.sub(r"Layer: L[0-9]", f"Layer: {target_layer}", content)
    content = re.sub(r"Status: .*", "Status: PROMOTED", content)
    dest_path.write_text(content, encoding="utf-8")

    print("✅ Promotion complete.")
    return True


def main():
    if len(sys.argv) != 3:
        print("Usage: python lpp_promote.py <file_path> <target_layer>")
        sys.exit(1)

    file_path = sys.argv[1]
    target_layer = sys.argv[2]

    if promote_file(file_path, target_layer):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
