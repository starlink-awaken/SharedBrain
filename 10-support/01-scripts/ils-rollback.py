#!/usr/bin/env python3
"""
S3 Rollback Utility — SharedBrain One-Click Reversibility
Physically reverts a file system change based on an Event ID.

Usage:
    python3 ils-rollback.py <event_id>
"""

import sys
from pathlib import Path

# Add project paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))

from ils_core import get_ils  # noqa: E402


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 ils-rollback.py <event_id>")
        sys.exit(1)

    event_id = sys.argv[1]
    ils = get_ils()

    print(f"🔄 S3: Initiating Rollback for Event [{event_id}]...")
    success = ils.rollback(event_id)

    if success:
        print("✨ Rollback complete.")
        sys.exit(0)
    else:
        print("❌ Rollback failed. Check logs for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()
