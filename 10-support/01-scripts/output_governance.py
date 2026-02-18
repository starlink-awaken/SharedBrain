#!/usr/bin/env python3
"""
Output Governance Script — RFC-012 Implementation
Standardizes 09-output directory structure and enforces archiving policies.
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = ROOT_DIR / "09-output"

STRUCTURE = {
    "01-reports": ["active", "audit", "project"],
    "02-archives": ["by-year", "superseded", "backups", "visuals"],
    "03-releases": ["manuals"],
}


def ensure_structure():
    print("creating directory structure...")
    for main, subs in STRUCTURE.items():
        main_path = OUTPUT_DIR / main
        main_path.mkdir(exist_ok=True)
        for sub in subs:
            (main_path / sub).mkdir(exist_ok=True)


def migrate_root_files():
    current_year = datetime.now().year

    for file in OUTPUT_DIR.glob("*.md"):
        if file.name in ["INDEX.md", "AGENTS.md"]:
            continue

        target_dir = OUTPUT_DIR / "01-09-output/01-reports/active"
        if "audit" in file.name.lower() or "review" in file.name.lower():
            target_dir = OUTPUT_DIR / "01-09-output/01-reports/audit"

        print(f"Moving {file.name} -> {target_dir.relative_to(OUTPUT_DIR)}")
        shutil.move(str(file), str(target_dir / file.name))


def migrate_legacy_folders():
    legacy_archive = OUTPUT_DIR / "02-archive"
    if legacy_archive.exists():
        target = OUTPUT_DIR / "02-archives"
        for item in legacy_archive.iterdir():
            if item.name.startswith("backup"):
                shutil.move(str(item), str(target / "backups" / item.name))
            else:
                year_dir = target / "by-year" / str(datetime.now().year)
                year_dir.mkdir(exist_ok=True)
                shutil.move(str(item), str(year_dir / item.name))
        try:
            legacy_archive.rmdir()
        except:
            pass

    if (OUTPUT_DIR / "manuals").exists():
        for item in (OUTPUT_DIR / "manuals").iterdir():
            shutil.move(str(item), str(OUTPUT_DIR / "03-releases/manuals" / item.name))
        (OUTPUT_DIR / "manuals").rmdir()

    if (OUTPUT_DIR / "visuals").exists():
        for item in (OUTPUT_DIR / "visuals").iterdir():
            shutil.move(str(item), str(OUTPUT_DIR / "02-archives/visuals" / item.name))
        (OUTPUT_DIR / "visuals").rmdir()

    if (OUTPUT_DIR / "03-drafts").exists():
        for item in (OUTPUT_DIR / "03-drafts").iterdir():
            shutil.move(str(item), str(OUTPUT_DIR / "01-09-output/01-reports/active" / item.name))
        (OUTPUT_DIR / "03-drafts").rmdir()


def main():
    print(f"Governance started for {OUTPUT_DIR}")
    ensure_structure()
    migrate_root_files()
    migrate_legacy_folders()
    print("Governance complete.")


if __name__ == "__main__":
    main()
