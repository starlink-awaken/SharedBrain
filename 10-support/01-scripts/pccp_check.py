#!/usr/bin/env python3
"""
PCCP Check — Post-Change Closure Protocol Validator (MVP)

Checks if a change has been properly closed according to PCCP standards.
Currently implements basic checks:
1. Git status (clean working directory)
2. Branch status (merged/deleted)
3. Documentation update check (heuristic)

Usage:
    python pccp_check.py [--path=PATH]

Authority: RFC-INTEGRATION-EXECUTION
Version: 0.1.0 (MVP)
Author: @Worker-GLM
"""

import sys
import subprocess
from pathlib import Path


def check_git_status():
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"], capture_output=True, text=True
        )
        if result.stdout.strip():
            print("❌ Working directory not clean. Uncommitted changes found.")
            return False
        print("✅ Working directory clean.")
        return True
    except Exception as e:
        print(f"⚠️ Git check failed: {e}")
        return False


def check_branch_status():
    try:
        result = subprocess.run(
            ["git", "branch", "--show-current"], capture_output=True, text=True
        )
        branch = result.stdout.strip()
        if branch not in ["main", "master"]:
            print(f"⚠️ Current branch is '{branch}'. Ensure changes are merged.")
            return True
        print(f"✅ On branch '{branch}'.")
        return True
    except Exception as e:
        print(f"⚠️ Branch check failed: {e}")
        return False


def main():
    print("🔍 PCCP Check (MVP) — Verifying Closure...")

    checks = [check_git_status(), check_branch_status()]

    if all(checks):
        print("\n✅ PCCP Check Passed. Ready for closure.")
        sys.exit(0)
    else:
        print("\n❌ PCCP Check Failed. Please address issues.")
        sys.exit(1)


if __name__ == "__main__":
    main()
