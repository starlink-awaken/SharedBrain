#!/usr/bin/env python3
"""
Hive CLI — Minimal task-oriented wrapper for SharedBrain

Usage:
    python hive.py rfc check [args...]

Examples:
    python hive.py rfc check --active
    python hive.py rfc check 06-context/30-areas/rfc/active/rfc--example--20260215.md

Authority: 04-governance/03-standards/document-standard.md
Version: 1.0.0
Author: @Worker-Codex
Created: 2026-02-15
"""

import sys
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"


def run_rfc_check(args):
    script_path = SCRIPTS_DIR / "rfc_check.py"
    if not script_path.exists():
        print("❌ Script not found: rfc_check.py")
        return 1

    cmd = [sys.executable, str(script_path)] + args
    try:
        subprocess.run(cmd, check=True)
        return 0
    except subprocess.CalledProcessError as exc:
        return exc.returncode


def print_help():
    print(__doc__)
    print("Commands:")
    print("  rfc check   Validate RFC documents (pass-through to rfc_check.py)")
    print("Options:")
    print("  --help      Show this help message")


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "help"):
        print_help()
        return 0

    if len(args) >= 2 and args[0] == "rfc" and args[1] == "check":
        return run_rfc_check(args[2:])

    print("❌ Unknown command. Use `python hive.py --help`.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
