"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Ops
Summary: 'Clean Boot: Wipes all databases and cell drafts for a fresh demonstration.'
---
"""

import os
import shutil
from pathlib import Path
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

def clean_boot():
    print("🔥 [CleanBoot] Initiating full system reset (Cold Start)...")
    
    # 1. Wipe Data Directory (Databases)
    data_dir = PathResolver.get_data_dir()
    if data_dir.exists():
        print(f"🗑️ [CleanBoot] Removing all databases in {data_dir}...")
        shutil.rmtree(data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
    
    # 2. Purge Z-Spore Cell Drafts
    root = PathResolver.get_root()
    cells_dir = root / "nucleus" / "Z-Spore" / "archetypes" / "cells"
    if cells_dir.exists():
        print(f"🧬 [CleanBoot] Purging distilled code in {cells_dir}...")
        for item in cells_dir.iterdir():
            if item.is_file() and item.name.startswith("distilled_") and item.suffix == ".py":
                item.unlink()
                print(f"  - Deleted: {item.name}")

    # 3. Clear Runtime Locks/PIDs
    runtime_dir = PathResolver.get_runtime_dir()
    if runtime_dir.exists():
        print(f"⚙️ [CleanBoot] Clearing runtime directory {runtime_dir}...")
        for item in runtime_dir.iterdir():
            if item.is_file():
                item.unlink()

    print("✨ [CleanBoot] System is now in a PURE state. Ready for demonstration.")

if __name__ == "__main__":
    clean_boot()
