import os
import re
import json
from pathlib import Path
from typing import Dict, List

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()

PATH_MAP = {
    "07-memory/02-state": "07-memory/02-state",
    "07-memory/04-learnings": "07-memory/04-learnings",
    "07-memory/05-knowledge": "07-memory/05-knowledge",
    "07-memory/06-archive": "07-memory/06-archive",
    "08-infrastructure/01-hive/bulletin.md": "08-infrastructure/01-hive/bulletin.md",
    "09-output/01-reports": "09-output/01-reports",
    "09-output/01-09-output/01-reports/": "09-output/01-09-output/01-reports/",
}

EXTENSIONS = [".py", ".md", ".json", ".yaml", ".yml", ".sh"]


class PathSelfHealer:
    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self.stats = {"scanned": 0, "fixed": 0, "errors": 0}

    def heal(self):
        print(f"🚀 Starting Path Self-Healing (Dry Run: {self.dry_run})")
        for ext in EXTENSIONS:
            for path in ROOT_DIR.rglob(f"*{ext}"):
                if ".git" in str(path) or "__pycache__" in str(path):
                    continue
                self._process_file(path)

        print(f"\n✅ Healing Complete: {json.dumps(self.stats, indent=2)}")

    def _process_file(self, file_path: Path):
        self.stats["scanned"] += 1
        try:
            content = file_path.read_text(encoding="utf-8")
            new_content = content
            file_changed = False

            for old_p, new_p in PATH_MAP.items():
                pattern = re.compile(r"(['\"\s]|^)" + re.escape(old_p) + r"([/'\"\s]|$)")

                matches = list(pattern.finditer(new_content))
                if matches:
                    for match in matches:
                        start, end = match.span()
                        line_no = new_content.count("\n", 0, start) + 1
                        context = new_content[
                            max(0, start - 20) : min(len(new_content), end + 20)
                        ].replace("\n", " ")
                        print(f"    [MATCH] Line {line_no}: ...{context}...")

                    new_content = pattern.sub(
                        lambda m: m.group(1) + new_p + m.group(2), new_content
                    )
                    file_changed = True

            if file_changed:
                if not self.dry_run:
                    file_path.write_text(new_content, encoding="utf-8")
                print(f"  [FIXED] {file_path.relative_to(ROOT_DIR)}")
                self.stats["fixed"] += 1

        except Exception as e:
            print(f"  [ERROR] {file_path}: {e}")
            self.stats["errors"] += 1


if __name__ == "__main__":
    healer = PathSelfHealer(dry_run=True)
    healer.heal()
