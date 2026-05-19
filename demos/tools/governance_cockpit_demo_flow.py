from __future__ import annotations
#!/usr/bin/env python3
"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
Summary: Governance cockpit demo flow runner — bridges generated bundle output into manifest consumer views.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance Cockpit Demo Flow ≡ Module
# 内涵 ≝ {Governance, Cockpit, Demo, Flow}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, GovernanceCockpitDemoFlow)}
# 功能 ⊢ {Governance_Cockpit, Cockpit_Demo, Demo_Init}
# =============================================================================


import json
import sys
from pathlib import Path

from demos.examples.demos import governance_cockpit_manifest_consumer as consumer


def resolve_manifest_path(path_arg: str) -> Path:
    """Resolve a bundle directory or direct manifest path to manifest.json."""
    path = Path(path_arg).expanduser().resolve()
    if path.is_dir():
        return path / "manifest.json"
    return path


def main(argv: list[str] | None = None) -> int:
    """Run the governance cockpit demo flow from a bundle or manifest path."""
    args = list(argv if argv is not None else sys.argv[1:])
    html_out = ""
    as_json = False
    task_id: str | None = None
    filtered_args: list[str] = []
    i = 0
    while i < len(args):
        current = args[i]
        if current == "--json":
            as_json = True
            i += 1
            continue
        if current == "--task-id" and i + 1 < len(args):
            task_id = str(args[i + 1]).strip()
            i += 2
            continue
        if current == "--html-out" and i + 1 < len(args):
            html_out = str(args[i + 1]).strip()
            i += 2
            continue
        filtered_args.append(current)
        i += 1
    args = filtered_args

    if not args:
        print(
            "Usage: python3 docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py "
            "[--json] [--task-id <task-id>] "
            "<bundle-dir|manifest.json> [--html-out <file>]"
        )
        return 1

    manifest_path = resolve_manifest_path(args[0])
    if not manifest_path.exists():
        print(f"Manifest not found: {manifest_path}")
        return 1

    if as_json:
        payload = consumer._filter_manifest_tasks(
            consumer.load_manifest(manifest_path),
            task_id=task_id,
        )
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print("Governance Cockpit Demo Flow")
    print(f"Manifest: {manifest_path}")
    for line in consumer.render_manifest_overview(manifest_path, task_id=task_id):
        print(line)

    if html_out:
        output_path = Path(html_out).expanduser().resolve()
        output_path.write_text(
            consumer.render_manifest_html_summary(manifest_path, task_id=task_id),
            encoding="utf-8",
        )
        print(f"HTML Summary: {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
