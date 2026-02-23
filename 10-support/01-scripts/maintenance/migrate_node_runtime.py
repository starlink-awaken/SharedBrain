#!/usr/bin/env python3
import os
import shutil
import subprocess
from pathlib import Path

# 🎯 Configuration
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
RUNTIME_DIR = ROOT_DIR / ".runtime"
NODES_STORE = RUNTIME_DIR / "nodes"

def migrate():
    print(f"🚀 [Migration] Starting Node runtime isolation...")
    
    # 1. Prepare isolated storage
    NODES_STORE.mkdir(parents=True, exist_ok=True)
    
    # 2. Find all node_modules directories (excluding .runtime)
    found_any = False
    for root, dirs, files in os.walk(ROOT_DIR):
        # Skip the isolation zone itself and standard ignores
        if ".runtime" in root or ".git" in root or "node_modules" in root:
            continue
            
        if "node_modules" in dirs:
            found_any = True
            src_path = Path(root) / "node_modules"
            
            # Skip if it's already a symlink
            if src_path.is_symlink():
                print(f"⏩ [Skip] Already isolated: {src_path}")
                continue
                
            # Create a unique slug based on path
            rel_path = src_path.parent.relative_to(ROOT_DIR)
            slug = str(rel_path).replace("/", "--").replace(".", "root")
            dest_path = NODES_STORE / f"{slug}-modules"
            
            print(f"📦 [Moving] {rel_path}/node_modules -> {dest_path}")
            
            # Move content
            if dest_path.exists():
                print(f"⚠️  [Warning] Destination {dest_path} already exists. Merging...")
                shutil.rmtree(dest_path)
            
            shutil.move(str(src_path), str(dest_path))
            
            # Create symlink
            # Use relative symlink for portability if possible, but absolute is safer for now
            os.symlink(dest_path, src_path)
            print(f"🔗 [Linked] {src_path} -> {dest_path}")

    if not found_any:
        print("✅ No physical node_modules found to migrate.")
    else:
        print("✨ Migration complete. Runtime isolation active.")

if __name__ == "__main__":
    migrate()
