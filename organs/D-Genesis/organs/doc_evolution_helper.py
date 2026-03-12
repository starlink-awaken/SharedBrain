from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Constraint: "[!!] DOC_EVOLUTION_HELPER"
Summary: 'DocEvolutionHelper — creates structured Markdown documents within the B-OS layer hierarchy.'
Authority: organs/D-Genesis/AGENTS.md
---
"""
import argparse
import logging
from datetime import datetime
from pathlib import Path

_log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent.parent

TYPES = {
    "protocol": {"layer": "L2", "dir": "02-Law/02-protocols"},
    "standard": {"layer": "L2", "dir": "02-Law/03-standards"},
    "knowledge": {"layer": "L3", "dir": "05-Memory"},
    "index": {"layer": "L1", "dir": "01-Mind"},
}


def create_doc(doc_type: str, title: str, custom_dir: str | None = None) -> None:
    config = TYPES.get(doc_type, {"layer": "L4", "dir": "06-Excrete"})
    date = datetime.now().strftime("%Y-%m-%d")

    target_dir = custom_dir if custom_dir else config["dir"]
    output_dir = ROOT / target_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = title.lower().replace(" ", "-").replace("(", "").replace(")", "").replace("/", "-") + ".md"
    if doc_type == "index":
        filename = "README.md"

    filepath = output_dir / filename

    layer = "L4"
    if "00-Soul" in target_dir:
        layer = "L-2"
    elif "01-Mind" in target_dir:
        layer = "L1"
    elif "02-Law" in target_dir:
        layer = "L2"
    elif "Z-Microkernel/organs" in target_dir:
        layer = "L3"

    content = f"""---
Type: {doc_type.capitalize()}
Status: ACTIVE
Version: '1.0.0'
Owner: '@Prime'
Layer: {layer}
Created: {date}
Summary: '{title}'
---

# {title}

"""
    filepath.write_text(content, encoding="utf-8")
    _log.info("✅ Created: %s", filepath.relative_to(ROOT))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    create_p = subparsers.add_parser("create")
    create_p.add_argument("--type", choices=list(TYPES.keys()) + ["index"], required=True)
    create_p.add_argument("--title", required=True)
    create_p.add_argument("--dir", help="Custom target directory")

    args = parser.parse_args()
    if args.command == "create":
        create_doc(args.type, args.title, args.dir)
