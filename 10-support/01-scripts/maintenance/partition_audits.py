import os
import shutil
from pathlib import Path
from datetime import datetime

AUDIT_DIR = Path("07-memory/09-audit")

def partition():
    print(f"📦 Partitioning {AUDIT_DIR} by Year/Month...")
    moved = 0
    for file_path in AUDIT_DIR.iterdir():
        if not file_path.is_file():
            continue
            
        if file_path.name == "INDEX.md":
            continue
            
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        year_month_dir = AUDIT_DIR / str(mtime.year) / f"{mtime.month:02d}"
        
        year_month_dir.mkdir(parents=True, exist_ok=True)
        
        shutil.move(str(file_path), str(year_month_dir / file_path.name))
        moved += 1

    print(f"✅ Moved {moved} files to partitioned directories.")

if __name__ == "__main__":
    partition()
