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
    filepath.write_text(content, encoding="utf-8")
    _log.info("✅ Created: {filepath.relative_to(ROOT)}")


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
