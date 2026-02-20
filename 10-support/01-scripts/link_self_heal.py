#!/usr/bin/env python3
"""
Link Self-Heal — Repairs broken knowledge links by matching 'knowledge-from-' prefix.
"""

import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
KNOWLEDGE_DIR = ROOT_DIR / "07-memory/05-knowledge"
LINK_REGEX = re.compile(r'\[([^\]]+)\]\(([^)]+\.md)(#[^)]+)?\)')

def run_heal():
    print(f"🏥 Starting link self-healing in {KNOWLEDGE_DIR}...")
    
    # 1. Map all existing knowledge files
    knowledge_files = {}
    for root, _, files in os.walk(KNOWLEDGE_DIR):
        for f in files:
            if f.endswith(".md"):
                knowledge_files[f] = Path(root) / f

    repairs = 0
    scanned = 0

    for root, _, files in os.walk(KNOWLEDGE_DIR):
        for f in files:
            if not f.endswith(".md"):
                continue
            
            filepath = Path(root) / f
            scanned += 1
            
            try:
                content = filepath.read_text(encoding="utf-8")
                new_content = content
                
                # Find all links
                # We do a replacement loop
                matches = list(LINK_REGEX.finditer(content))
                for match in matches:
                    text = match.group(1)
                    target = match.group(2)
                    anchor = match.group(3) or ""
                    
                    target_filename = os.path.basename(target)
                    target_abs_path = (Path(root) / target).resolve()
                    
                    if not target_abs_path.exists():
                        healed_name = f"knowledge-from-{target_filename}"
                        if healed_name in knowledge_files:
                            new_target = target.replace(target_filename, healed_name)
                            old_link = f"[{text}]({target}{anchor})"
                            new_link = f"[{text}]({new_target}{anchor})"
                            
                            new_content = new_content.replace(old_link, new_link)
                            repairs += 1
                            print(f"   [FIXED] {f}: {target} -> {new_target}")

                if new_content != content:
                    filepath.write_text(new_content, encoding="utf-8")
                    
            except Exception as e:
                print(f"   [ERROR] Failed to process {f}: {e}")

    print(f"\n✅ Healing complete. Scanned: {scanned} | Repaired: {repairs}")

if __name__ == "__main__":
    run_heal()
