#!/usr/bin/env python3
"""
WAL Checkpoint Utility — Project Apex T4
Safely checkpoints all SQLite WAL files to prevent unbounded growth.
Run before backups or when WAL files are large.
"""
import sqlite3
import sys
from pathlib import Path

EXCLUDED_PATHS = {'node_modules', '.runtime', '11-backups', '09-audit', '.git'}
ROOT = Path(__file__).parent.parent.parent


def checkpoint_all(mode: str = "PASSIVE", verbose: bool = True) -> dict:
    results = {"ok": [], "error": []}
    for db_path in sorted(ROOT.rglob("*.db")):
        if any(ex in str(db_path) for ex in EXCLUDED_PATHS):
            continue
        wal = db_path.with_suffix(".db-wal")
        if not wal.exists():
            continue
        try:
            con = sqlite3.connect(str(db_path))
            con.execute(f"PRAGMA wal_checkpoint({mode})")
            con.close()
            results["ok"].append(str(db_path.relative_to(ROOT)))
            if verbose:
                print(f"  ✓ {db_path.relative_to(ROOT)}")
        except Exception as e:
            results["error"].append((str(db_path.relative_to(ROOT)), str(e)))
            if verbose:
                print(f"  ✗ {db_path.relative_to(ROOT)}: {e}", file=sys.stderr)
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Checkpoint SQLite WAL files")
    parser.add_argument("--mode", default="PASSIVE",
                        choices=["PASSIVE", "FULL", "RESTART", "TRUNCATE"],
                        help="WAL checkpoint mode")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()
    print(f"🔄 WAL checkpoint ({args.mode})...")
    results = checkpoint_all(mode=args.mode, verbose=not args.quiet)
    print(f"✅ {len(results['ok'])} checkpointed, {len(results['error'])} errors")
    if results["error"]:
        sys.exit(1)
