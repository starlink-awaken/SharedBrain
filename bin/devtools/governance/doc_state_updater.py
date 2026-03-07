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
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def main():
    parser = argparse.ArgumentParser(description='State Document Updater')
    parser.add_argument('--dry-run', action='store_true', help='Show changes without applying')
    parser.add_argument('--format', choices=['markdown', 'json'], default='markdown', help='Output format')
    args = parser.parse_args()

    project_root = Path(__file__).parent.parent.parent

    # Use the docs_alignment tools to scan
    try:
        from bin.devtools.docs_alignment.cli import scan_and_analyze
        result = scan_and_analyze(project_root / 'docs', project_root)

        if args.format == 'json':
            print(json.dumps(result, indent=2))
        else:
            print("# State Document Analysis")
            print(f"\nTotal declarations: {result.get('total_declarations', 0)}")
            print(f"Matched: {result.get('matched', 0)}")
            print(f"Alignment rate: {result.get('alignment_rate', 'N/A')}")

            print("\n## Recommendations")
            for rec in result.get('recommendations', [])[:10]:
                print(f"- {rec}")

        if not args.dry_run:
            print("\n[INFO] Run with --dry-run to see changes without applying")

    except ImportError as e:
        print(f"Error: {e}")
        print("Please ensure bin/devtools/docs_alignment is properly installed")


if __name__ == '__main__':
    main()
