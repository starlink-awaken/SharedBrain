from __future__ import annotations
#!/usr/bin/env python3
"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/tools/AGENTS.md
Layer: L3
Summary: Governance cockpit demo runner — generates compact consumer artifacts from an existing cockpit bundle.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance Cockpit Demo Runner ≡ Module
# 内涵 ≝ {Governance, Cockpit, Demo, Runner}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, GovernanceCockpitDemoRunner)}
# 功能 ⊢ {Governance_Cockpit, Cockpit_Demo, Demo_Init}
# =============================================================================


import json
import sys
from pathlib import Path

from demos.examples.demos import governance_cockpit_manifest_consumer as consumer
from demos.tools import governance_cockpit_demo_flow as flow


def _default_output_dir(bundle_or_manifest: Path) -> Path:
    """Return a stable default output directory near the source bundle."""
    if bundle_or_manifest.is_dir():
        return bundle_or_manifest / "consumer-artifacts"
    return bundle_or_manifest.parent / "consumer-artifacts"


def main(argv: list[str] | None = None) -> int:
    """Generate human and machine-consumable artifacts from a cockpit bundle manifest."""
    args = list(argv if argv is not None else sys.argv[1:])
    task_id: str | None = None
    output_dir_arg = ""
    filtered_args: list[str] = []
    i = 0
    while i < len(args):
        current = args[i]
        if current == "--task-id" and i + 1 < len(args):
            task_id = str(args[i + 1]).strip()
            i += 2
            continue
        if current == "--output-dir" and i + 1 < len(args):
            output_dir_arg = str(args[i + 1]).strip()
            i += 2
            continue
        filtered_args.append(current)
        i += 1
    args = filtered_args

    if not args:
        print(
            "Usage: python3 docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_runner.py "
            "[--task-id <task-id>] [--output-dir <dir>] <bundle-dir|manifest.json>"
        )
        return 1

    source_path = Path(args[0]).expanduser().resolve()
    manifest_path = flow.resolve_manifest_path(str(source_path))
    if not manifest_path.exists():
        print(f"Manifest not found: {manifest_path}")
        return 1

    output_dir = (
        Path(output_dir_arg).expanduser().resolve()
        if output_dir_arg
        else _default_output_dir(source_path)
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    filtered_payload = consumer._filter_manifest_tasks(
        consumer.load_manifest(manifest_path),
        task_id=task_id,
    )
    html_path = output_dir / "consumer-summary.html"
    json_path = output_dir / "consumer-summary.json"

    html_path.write_text(
        consumer.render_manifest_html_summary(manifest_path, task_id=task_id),
        encoding="utf-8",
    )
    json_path.write_text(
        json.dumps(filtered_payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("Governance Cockpit Demo Runner")
    print(f"Manifest: {manifest_path}")
    if task_id:
        print(f"Task Filter: {task_id}")
    for line in consumer.render_manifest_overview(manifest_path, task_id=task_id):
        print(line)
    print(f"HTML Summary: {html_path}")
    print(f"JSON Summary: {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
