"""
Triple Layer Bot (Antibody)
Location: 08-infrastructure/02-systems/antibody/bots/triple_layer_bot.py
Description: Enforces R2 (Triple-Layer Loading) by inserting Formal Summary sections.
"""

import os
import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.append(ROOT_DIR)

IGNORE_DIRS = {
    ".git",
    ".obsidian",
    ".trash",
    "node_modules",
    "__pycache__",
    ".DS_Store",
    "06-context/01-rfc/active/reviews",
    "09-output",
    ".spec-workflow",
    ".ruff_cache",
    ".claude",
    ".github",
    ".vscode",
    ".idea",
}


class TripleLayerBot:
    def __init__(self, root_dir: str = ROOT_DIR):
        self.root_dir = Path(root_dir)

    def scan_and_fix(self, dry_run: bool = True):
        print(f"[TripleLayerBot] Scanning for R2 violations (Dry Run: {dry_run})...")
        count = 0

        for root, dirs, files in os.walk(self.root_dir):
            # Filter ignored directories
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

            for file in files:
                if not file.endswith(".md"):
                    continue

                path = Path(root) / file

                # Skip ignored files
                if file in [
                    "README.md",
                    "LICENSE",
                    "CLAUDE.md",
                    "AGENTS.md",
                    "SOUL.md",
                    "METAX.md",
                ]:
                    continue

                self._process_file(path, dry_run)
                count += 1

        print(f"[TripleLayerBot] Scanned {count} files.")

    def _process_file(self, path: Path, dry_run: bool):
        try:
            content = path.read_text(encoding="utf-8")
        except Exception:
            return

        # Check for Formal Summary
        if "## 0. 形式化摘要 ≝" in content:
            return

        # Insert Formal Summary
        # Strategy: Insert after Frontmatter (if exists) or at top

        template = (
            "\n## 0. 形式化摘要 ≝\n\n"
            "```\n"
            f"{path.stem.replace('-', '').capitalize()} ≝ {{ ... }}\n"
            "```\n\n"
        )

        new_content = ""
        if content.startswith("---"):
            # Find end of frontmatter
            end_idx = content.find("\n---", 3)
            if end_idx != -1:
                insert_pos = end_idx + 4
                new_content = content[:insert_pos] + template + content[insert_pos:]
            else:
                # Broken frontmatter, append to top
                new_content = template + content
        else:
            new_content = template + content

        if dry_run:
            print(f"  [Dry Run] Would insert Formal Summary in {path.name}")
        else:
            try:
                path.write_text(new_content, encoding="utf-8")
                print(f"  [Fixed] Inserted Formal Summary in {path.name}")
            except Exception as e:
                print(f"  [Error] Failed to write {path.name}: {e}")


if __name__ == "__main__":
    bot = TripleLayerBot()
    bot.scan_and_fix(dry_run=False)
