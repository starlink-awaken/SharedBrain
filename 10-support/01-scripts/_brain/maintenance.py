import sys
import os
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.resolve()

def purge_cache():
    print("🧹 Purging __pycache__ and temporary files...")
    for p in ROOT_DIR.rglob("__pycache__"):
        import shutil
        shutil.rmtree(p)
    print("✅ Cache purged.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "purge-cache":
            purge_cache()
