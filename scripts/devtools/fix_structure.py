#!/usr/bin/env python3
"""Fix nested D_Harvest/D_Harvest directory structure"""

import shutil
from pathlib import Path

# Source: nested D_Harvest/D_Harvest/
# Target: D_Harvest/ (single level)
source = Path("/Volumes/Work/Workspace/SharedBrain/organs/D_Harvest/D_Harvest")
target = Path("/Volumes/Work/Workspace/SharedBrain/organs/D_Harvest")

print(f"Source exists: {source.exists()}")
print(f"Target exists: {target.exists()}")

if source.exists():
    print(f"\nMoving contents from {source} to {target}...")

    # Move all contents up one level
    for item in source.iterdir():
        if item.name in [".", ".."]:
            continue

        dest = target / item.name
        print(f"  Moving {item.name} -> {dest}")

        if dest.exists():
            if dest.is_dir():
                shutil.rmtree(dest)
            else:
                dest.unlink()

        shutil.move(str(item), str(dest))

    # Remove the now-empty nested directory
    print(f"\nRemoving empty nested directory: {source}")
    source.rmdir()

    print("\n✅ Structure fixed!")
else:
    print("Source directory does not exist!")
