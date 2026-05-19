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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Doc Evolution Helper ≡ Module
# 内涵 ≝ {Doc, Evolution, Helper}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DocEvolutionHelper)}
# 功能 ⊢ {Doc_Evolution, Evolution_Helper, Helper_Init}
# =============================================================================

import argparse
import logging
from datetime import datetime

_log = logging.getLogger(__name__)

from nucleus.Z_Microkernel.facades import get_path_resolver

_log = logging.getLogger(__name__)
_resolver = get_path_resolver()

TYPES = {
    "protocol": {"layer": "L2"},
    "standard": {"layer": "L2"},
    "knowledge": {"layer": "L3"},
    "index": {"layer": "L1"},
}


def create_doc(doc_type: str, title: str, custom_dir: str | None = None) -> None:
    config = TYPES.get(doc_type, {"layer": "L4"})
    date = datetime.now().strftime("%Y-%m-%d")

    filename = (
        title.lower().replace(" ", "-").replace("(", "").replace(")", "").replace("/", "-") + ".md"
    )
    if doc_type == "index":
        filename = "README.md"

    # ── Resolve Output Path ──────────
    root = _resolver.get_project_root()
    if custom_dir:
        output_path = root / custom_dir / filename
    elif doc_type == "protocol":
        output_path = root / "nucleus" / "Z-Core" / "L2-Law" / "protocols" / filename
    elif doc_type == "standard":
        output_path = root / "nucleus" / "Z-Core" / "L2-Law" / "standards" / filename
    elif doc_type == "knowledge":
        output_path = root / "data" / "organs" / "memory" / "knowledge" / filename
    else:
        # Fallback to archive
        output_path = root / "data" / "archive" / "docs" / filename

    output_path.parent.mkdir(parents=True, exist_ok=True)

    layer = config["layer"]
    # Dynamic layer detection based on target path
    if "L2-Law" in str(output_path):
        layer = "L2"
    elif "data/organs/memory" in str(output_path):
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
    output_path.write_text(content, encoding="utf-8")
    _log.info("✅ Created: %s", output_path.relative_to(root))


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
