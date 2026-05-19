from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Doc State Updater ≡ Module
# 内涵 ≝ {Doc, State, Updater}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, DocStateUpdater)}
# 功能 ⊢ {Doc_State, State_Updater, Updater_Init}
# =============================================================================

"""
State Document Updater - Manual Trigger

This script helps identify and update state documents that may be out of sync.
Run this manually before major commits or releases.

Usage:
    python bin/devtools/doc_state_updater.py [--dry-run]
"""

import argparse
import json
from pathlib import Path

import click

# Add project root to path
# [PB-5] sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def main():
    parser = argparse.ArgumentParser(description="State Document Updater")
    parser.add_argument("--dry-run", action="store_true", help="Show changes without applying")
    parser.add_argument(
        "--format", choices=["markdown", "json"], default="markdown", help="Output format"
    )
    args = parser.parse_args()

    project_root = Path(__file__).parent.parent.parent

    # Use the docs_alignment tools to scan
    try:
        from bin.devtools.docs_alignment.cli import scan_and_analyze

        result = scan_and_analyze(project_root / "docs", project_root)

        if args.format == "json":
            click.echo(json.dumps(result, indent=2))
        else:
            click.echo("# State Document Analysis")
            click.echo(f"\nTotal declarations: {result.get('total_declarations', 0)}")
            click.echo(f"Matched: {result.get('matched', 0)}")
            click.echo(f"Alignment rate: {result.get('alignment_rate', 'N/A')}")

            click.echo("\n## Recommendations")
            for rec in result.get("recommendations", [])[:10]:
                click.echo(f"- {rec}")

        if not args.dry_run:
            click.echo("\n[INFO] Run with --dry-run to see changes without applying")

    except ImportError as e:
        click.echo(f"Error: {e}")
        click.echo("Please ensure bin/devtools/docs_alignment is properly installed")


if __name__ == "__main__":
    main()
