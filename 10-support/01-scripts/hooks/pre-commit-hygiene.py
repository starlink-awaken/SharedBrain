#!/usr/bin/env python3
import subprocess
import sys
import os


def run_hygiene_check():
    print("🛡️ [Pre-commit] Running SharedBrain System Hygiene Check...")

    # Get staged files
    cmd = ["git", "diff", "--cached", "--name-only"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    staged_files = result.stdout.splitlines()

    if not staged_files:
        return True

    # Run hygiene-check.py on staged files (simulated for now)
    # In production, we would pass the list of files to the script
    cmd = ["python3", "10-support/01-scripts/hygiene-check.py"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)

    if "❌" in result.stdout:
        print(result.stdout)
        print("\n🛑 [Pre-commit] Hygiene check FAILED. Please fix the violations above.")
        return False

    print("✅ [Pre-commit] Hygiene check passed.")
    return True


if __name__ == "__main__":
    if not run_hygiene_check():
        sys.exit(1)
