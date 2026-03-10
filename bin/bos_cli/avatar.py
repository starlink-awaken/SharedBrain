"""
---
Type: Command
Status: ACTIVE
Layer: L3
Domain: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
---
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pathlib import Path


def list_roles():
    roles_dir = Path(__file__).parent.parent / "config" / "roles"
    if not roles_dir.exists():
        print("No roles directory found")
        return []
    return [f.stem for f in roles_dir.glob("*.md")]


def run_avatar_select():
    roles = list_roles()
    if not roles:
        print("No roles available")
        return

    print("Available avatars:")
    for i, role in enumerate(roles, 1):
        print(f"  {i}. {role}")

    try:
        choice = input("\nSelect avatar (number): ").strip()
        idx = int(choice) - 1
        if 0 <= idx < len(roles):
            selected = roles[idx]
            print(f"\n>>> Possessing avatar: {selected}")
            print("[TODO: Launch TUI with ContextInjector]")
        else:
            print("Invalid selection")
    except (ValueError, KeyboardInterrupt):
        print("\nCancelled")


if __name__ == "__main__":
    run_avatar_select()
