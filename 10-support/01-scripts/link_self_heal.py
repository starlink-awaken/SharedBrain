import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
LINK_REGEX = re.compile(r'\[([^\]]+)\]\(([^)#\s]+\.md)(#[^)]+)?\)')

# Root files that are often mis-linked
ROOT_FILES = ["SOUL.md", "METAX.md", "AGENTS.md", "README.md", "CONTRIBUTING.md", "LICENSE"]

def resolve_link(current_file: Path, target: str) -> str:
    """
    Attempts to find the correct path for a broken link.
    """
    target_filename = os.path.basename(target)
    
    # 1. Check if it's a known root file
    if target_filename in ROOT_FILES:
        # Calculate relative path from current_file to ROOT_DIR / target_filename
        rel_to_root = os.path.relpath(ROOT_DIR / target_filename, current_file.parent)
        return rel_to_root

    # 2. Search for the file in the entire project
    for root, _, files in os.walk(ROOT_DIR):
        if target_filename in files:
            found_abs_path = Path(root) / target_filename
            return os.path.relpath(found_abs_path, current_file.parent)
            
    # 3. Try knowledge-from- prefix (already in previous script)
    healed_name = f"knowledge-from-{target_filename}"
    for root, _, files in os.walk(ROOT_DIR):
        if healed_name in files:
            found_abs_path = Path(root) / healed_name
            return os.path.relpath(found_abs_path, current_file.parent)

    return None

def run_heal():
    print(f"🏥 Starting Advanced Link Self-Healing in {ROOT_DIR}...")
    
    repairs = 0
    scanned = 0

    # We scan all .md files in the repo, excluding some dirs
    exclude_dirs = [".git", ".venv", "node_modules", "99-backup", "Archive"]

    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for f in files:
            if not f.endswith(".md"):
                continue
            
            filepath = Path(root) / f
            scanned += 1
            
            try:
                content = filepath.read_text(encoding="utf-8")
                new_content = content
                
                # Find all links
                matches = list(LINK_REGEX.finditer(content))
                for match in matches:
                    text = match.group(1)
                    target = match.group(2)
                    anchor = match.group(3) or ""
                    
                    # Ignore absolute links or URLs
                    if target.startswith(("http", "https", "mailto", "/")):
                        continue
                        
                    target_path = (filepath.parent / target).resolve()
                    
                    if not target_path.exists():
                        new_target = resolve_link(filepath, target)
                        if new_target and new_target != target:
                            old_link = f"[{text}]({target}{anchor})"
                            new_link = f"[{text}]({new_target}{anchor})"
                            
                            if old_link in new_content:
                                new_content = new_content.replace(old_link, new_link)
                                repairs += 1
                                print(f"   [FIXED] {filepath.relative_to(ROOT_DIR)}: {target} -> {new_target}")

                if new_content != content:
                    filepath.write_text(new_content, encoding="utf-8")
                    
            except Exception as e:
                print(f"   [ERROR] Failed to process {f}: {e}")

    print(f"\n✅ Advanced Healing complete. Scanned: {scanned} | Repaired: {repairs}")

if __name__ == "__main__":
    run_heal()
