import os
import yaml
import re
import fnmatch
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

def load_layermap():
    layermap_path = ROOT_DIR / ".layermap.yaml"
    if not layermap_path.exists():
        return {}
    try:
        with open(layermap_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return {}

def resolve_layer(rel_path, layer_map_config):
    if not layer_map_config:
        return "L4"

    # 1. Check Exceptions
    ignored = layer_map_config.get("exceptions", {}).get("ignored", [])
    for pattern in ignored:
        if fnmatch.fnmatch(rel_path, pattern):
            return "L4"
            
    readonly = layer_map_config.get("exceptions", {}).get("readonly", [])
    for pattern in readonly:
        if fnmatch.fnmatch(rel_path, pattern):
            return "L4"

    # 2. Check Layer Mapping
    mapping = layer_map_config.get("layer_mapping", {})
    layers = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
    
    for layer in layers:
        patterns = mapping.get(layer, [])
        for pattern in patterns:
            if fnmatch.fnmatch(rel_path, pattern):
                return layer

    # 3. Default based on directory
    first_dir = rel_path.split("/")[0]
    directory_map = {
        "00-origin": "L-2",
        "01-philosophy": "L-1",
        "02-heaven": "L0",
        "03-vision": "L1",
        "04-governance": "L2",
        "05-actors": "L3",
        "06-context": "L3",
        "07-memory": "L4",
        "08-infrastructure": "L4",
        "09-output": "L4",
        "10-support": "L4",
    }
    
    return directory_map.get(first_dir, "L4")

def run_heal():
    print("🛡️ Starting Layer Frontmatter Self-Healing...")
    layer_map = load_layermap()
    fixed = 0
    scanned = 0
    
    exclude_dirs = [".git", ".venv", "node_modules", "99-backup"]

    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for f in files:
            if not f.endswith(".md"):
                continue
            
            filepath = Path(root) / f
            rel_path = str(filepath.relative_to(ROOT_DIR))
            scanned += 1
            
            resolved_layer = resolve_layer(rel_path, layer_map)
            
            try:
                content = filepath.read_text(encoding="utf-8")
                if not content.startswith("---"):
                    continue
                
                # Use raw string for regex
                match = re.search(r'Layer:\s*[\'"]?([L\d\-]+)[\'"]?', content)
                if match:
                    declared_layer = match.group(1)
                    if declared_layer != resolved_layer:
                        # Fix it
                        new_content = re.sub(
                            r'Layer:\s*[\'"]?[L\d\-]+[\'"]?', 
                            f'Layer: {resolved_layer}', 
                            content
                        )
                        filepath.write_text(new_content, encoding="utf-8")
                        fixed += 1
                        print(f"   [FIXED] {rel_path}: {declared_layer} -> {resolved_layer}")
            except Exception as e:
                print(f"   [ERROR] {rel_path}: {e}")

    print(f"\n✅ Layer healing complete. Scanned: {scanned} | Fixed: {fixed}")

if __name__ == "__main__":
    run_heal()
