import os
import sys
import re
from typing import List, Dict, Any
from pathlib import Path

# Add project root to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.append(ROOT_DIR)

# Import Reflex
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../reflex")))
try:
    from reflex import reflex
except ImportError:
    print("Warning: Reflex module not found. Antibody running in standalone mode.")
    reflex = None

# Import Bots
sys.path.append(os.path.join(os.path.dirname(__file__), "bots"))
try:
    from lint_fixer import LintFixer
    from structure_guard import StructureGuard
except ImportError:
    print("Warning: Bots not found.")
    LintFixer = None
    StructureGuard = None

# Import LinkFixer
sys.path.append(os.path.join(ROOT_DIR, "10-support/01-scripts"))
try:
    import link_fixer
except ImportError:
    print("Warning: link_fixer module not found.")
    link_fixer = None


class Antibody:
    """
    Antibody: The Immune System of SharedBrain.
    Listens for MAINTENANCE events and dispatches fixer bots.
    """

    def __init__(self):
        self.reflex = reflex
        self.lint_fixer = LintFixer() if LintFixer else None
        self.structure_guard = StructureGuard() if StructureGuard else None

        if self.reflex:
            self.reflex.on("MAINTENANCE", self.on_maintenance)
            print("[Antibody] Listening for MAINTENANCE events.")

    def on_maintenance(self, payload: Dict[str, Any]):
        print(f"[Antibody] Received MAINTENANCE event: {payload}")
        self.run_link_fixer()
        self.run_lint_fixer()
        self.run_structure_guard()

    def run_link_fixer(self):
        print("[Antibody] Deploying LinkFixer bot...")
        if not link_fixer:
            print("[Antibody] LinkFixer not available.")
            return

        print("[Antibody] LinkFixer: Scanning for broken links...")
        count = 0
        scan_path = Path(ROOT_DIR)

        # Scan all markdown files
        for file_path in scan_path.rglob("*.md"):
            # Skip archive by default
            if "09-output/02-archive" in str(file_path):
                continue

            # Use link_fixer to process (dry run by default for safety in MVP)
            # To apply changes, we would pass apply=True
            # For now, let's just report what would be fixed
            if link_fixer.process_file(file_path, apply=False):
                print(f"[Antibody] LinkFixer: Found issues in {file_path.relative_to(ROOT_DIR)}")
                count += 1

        if count == 0:
            print("[Antibody] LinkFixer: System is healthy. No broken links found.")
        else:
            print(f"[Antibody] LinkFixer: Found {count} files with broken links.")

    def run_lint_fixer(self):
        print("[Antibody] Deploying LintFixer bot...")
        if not self.lint_fixer:
            print("[Antibody] LintFixer not available.")
            return

        issues = self.lint_fixer.scan(ROOT_DIR)
        if not issues:
            print("[Antibody] LintFixer: System is healthy.")
        else:
            print(f"[Antibody] LintFixer: Found {len(issues)} issues.")
            for issue in issues[:5]:  # Limit output
                print(f"  - {issue}")

    def run_structure_guard(self):
        print("[Antibody] Deploying StructureGuard bot...")
        if not self.structure_guard:
            print("[Antibody] StructureGuard not available.")
            return

        issues = self.structure_guard.scan(ROOT_DIR)
        if not issues:
            print("[Antibody] StructureGuard: System is healthy.")
        else:
            print(f"[Antibody] StructureGuard: Found {len(issues)} issues.")
            for issue in issues:
                print(f"  - {issue}")


if __name__ == "__main__":
    antibody = Antibody()
    # Keep alive to listen
    import time

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
