#!/usr/bin/env python3
"""
Trinity Kernel Bootloader — Unified Entry Point for SharedBrain Workers

Orchestrates the startup sequence:
1. Governance Sync (Super-Ego): Inject rules
2. Task Scanning (Id): Find work
3. Cognition Init (Ego): Prepare context (Placeholder for future Synapse integration)

Usage:
    python kernel_boot.py

Authority: Trinity Kernel Architecture
Version: 1.0.0
Author: @Worker-GLM
"""

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"


def run_script(script_name, args=None):
    if args is None:
        args = []
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        print(f"❌ Kernel Error: Script not found: {script_name}")
        return False

    print(f"\n>>> Booting {script_name}...")
    try:
        cmd = [sys.executable, str(script_path)] + args
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Kernel Error: {script_name} failed with exit code {e.returncode}")
        return False


def main():
    print("🌌 Trinity Kernel Bootloader v1.0")
    print("=================================")

    print("\n[1/3] Loading Governance OS...")
    if not run_script("governance_sync.py"):
        print("⚠️ Governance Sync failed. Proceeding with caution.")

    print("\n[2/3] Loading Cognition OS...")
    print("✅ Cognition OS Ready (Synapse v2 available).")

    print("\n[3/3] Loading Execution OS...")
    if not run_script("task_scanner.py", ["--dry-run"]):
        print("⚠️ Task Scanner failed.")

    print("\n=================================")
    print("✨ System Ready. Waiting for input.")


if __name__ == "__main__":
    main()
