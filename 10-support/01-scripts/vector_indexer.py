#!/usr/bin/env python3
"""
Vector Indexer — SharedBrain Incremental Memory Indexer
------------------------------------------------------
Scans knowledge and memory directories, detects new or modified files,
and updates the vector metadata store incrementally.
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
VECTOR_STORE_PATH = ROOT_DIR / "07-memory/03-vector/metadata.json"
INDEX_STATE_PATH = ROOT_DIR / "07-memory/03-vector/index_state.json"
TARGET_DIRS = [
    "07-memory/05-knowledge",
    "01-philosophy/03-theory",
    "00-origin/01-meta-vision"
]

def get_file_hash(path: Path) -> str:
    """Compute SHA256 of file content."""
    hasher = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def run_indexer():
    print(f"🚀 Starting incremental vector indexing...")
    
    # Load state
    os.makedirs(VECTOR_STORE_PATH.parent, exist_ok=True)
    state = {}
    if INDEX_STATE_PATH.exists():
        with open(INDEX_STATE_PATH, 'r') as f:
            state = json.load(f)
            
    store = {}
    if VECTOR_STORE_PATH.exists():
        with open(VECTOR_STORE_PATH, 'r') as f:
            store = json.load(f)

    new_files = 0
    updated_files = 0
    
    for target in TARGET_DIRS:
        target_path = ROOT_DIR / target
        if not target_path.exists():
            continue
            
        for path in target_path.rglob("*.md"):
            rel_path = str(path.relative_to(ROOT_DIR))
            mtime = path.stat().st_mtime
            
            # Check if needs update
            if rel_path in state and state[rel_path]['mtime'] == mtime:
                continue
                
            # Perform "indexing" (in Phase 1 this is just metadata extraction)
            file_hash = get_file_hash(path)
            if rel_path not in state:
                new_files += 1
            else:
                updated_files += 1
                
            # Update store
            store[rel_path] = {
                "id": file_hash[:12],
                "path": rel_path,
                "indexed_at": datetime.now().isoformat(),
                "type": "document",
                "summary": f"Incremental index entry for {path.name}"
            }
            
            # Update state
            state[rel_path] = {
                "mtime": mtime,
                "hash": file_hash
            }

    # Save
    with open(VECTOR_STORE_PATH, 'w') as f:
        json.dump(store, f, indent=2, ensure_ascii=False)
    with open(INDEX_STATE_PATH, 'w') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
        
    print(f"✅ Indexing complete.")
    print(f"   New: {new_files} | Updated: {updated_files} | Total: {len(store)}")

if __name__ == "__main__":
    run_indexer()
