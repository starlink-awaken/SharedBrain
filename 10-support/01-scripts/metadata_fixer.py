#!/usr/bin/env python3
"""
Metadata Fixer — SharedBrain Automatic Frontmatter Alignment
------------------------------------------------------------
Aligns the 'Layer:' field in markdown frontmatter with the official
layermap configuration to resolve consistency audit violations.
"""

import os
import sys
from pathlib import Path

# Add script dir to path for imports
script_dir = Path(__file__).parent.resolve()
sys.path.append(str(script_dir))

from consistency_audit import load_layermap, resolve_layer

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

def fix_metadata():
    print(f"🛠️ Starting frontmatter alignment...")
    layer_config = load_layermap()
    
    fixed = 0
    scanned = 0
    
    for root, dirs, files in os.walk(ROOT_DIR):
        # Skip directories
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ["99-backup", "node_modules", ".venv", "backups", "Archive", "Superseded"]]
        
        for f in files:
            if not f.endswith(".md"):
                continue
                
            filepath = Path(root) / f
            rel_path = str(filepath.relative_to(ROOT_DIR))
            scanned += 1
            
            try:
                content = filepath.read_text(encoding="utf-8")
                if not content.startswith("---"):
                    continue
                    
                parts = content.split("---", 2)
                if len(parts) < 3:
                    continue
                    
                frontmatter = parts[1]
                body = parts[2]
                
                resolved_layer = resolve_layer(rel_path, layer_config)
                if resolved_layer == "unknown":
                    continue
                    
                lines = frontmatter.splitlines()
                new_lines = []
                needs_update = False
                found_layer = False
                
                for line in lines:
                    if line.strip().startswith("Layer:"):
                        found_layer = True
                        current_layer = line.split(":", 1)[1].strip().strip("'").strip('"')
                        if current_layer != resolved_layer:
                            new_lines.append(f"Layer: {resolved_layer}")
                            needs_update = True
                        else:
                            new_lines.append(line)
                    else:
                        new_lines.append(line)
                
                if not found_layer:
                    new_lines.append(f"Layer: {resolved_layer}")
                    needs_update = True

                if needs_update:
                    new_frontmatter = "\n".join(new_lines)
                    new_content = f"---{new_frontmatter}\n---{body}"
                    filepath.write_text(new_content, encoding="utf-8")
                    fixed += 1
                    if fixed <= 10:
                        print(f"   [FIXED] {rel_path}: -> {resolved_layer}")
                    elif fixed == 11:
                        print(f"   ...")

            except Exception as e:
                print(f"   [ERROR] {rel_path}: {e}")

    print(f"\n✅ Alignment complete. Scanned: {scanned} | Fixed: {fixed}")

if __name__ == "__main__":
    fix_metadata()
