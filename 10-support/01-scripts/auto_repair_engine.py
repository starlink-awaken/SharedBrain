import os
import re
import shutil
from pathlib import Path
from typing import List, Dict

class AutoRepairEngine:
    """
    Level 2 Repair Engine: Automatically fixes naming violations and broken links.
    """
    
    LINK_REGEX = re.compile(r'\[([^\]]+)\]\(([^)#\s]+\.[a-z0-9]+)(#[^)]+)?\)')
    
    # Files to never rename
    PROTECTED_FILES = {"README.md", "SOUL.md", "METAX.md", "AGENTS.md", "CONTRIBUTING.md", "LICENSE", "INDEX.md"}

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.rename_map = {} # Original basename -> Corrected kebab-case basename

    def _to_kebab_case(self, name: str) -> str:
        """Converts filename to lowercase kebab-case."""
        stem = Path(name).stem
        ext = Path(name).suffix
        
        # Replace underscores and camelCase with hyphens
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1-\2', stem)
        s2 = re.sub('([a-z0-9])([A-Z])', r'\1-\2', s1).lower()
        new_stem = s2.replace('_', '-').replace(' ', '-')
        
        # Clean double hyphens
        new_stem = re.sub('-+', '-', new_stem)
        
        return f"{new_stem}{ext}"

    def repair_naming(self):
        """Phase A: Renames files and collects mappings."""
        print(f"Repair: Scanning for naming violations in {self.root_dir}...")
        
        for root, dirs, files in os.walk(self.root_dir):
            if ".git" in root or "node_modules" in root or ".venv" in root:
                continue
                
            for f in files:
                if f in self.PROTECTED_FILES or not f.endswith(".md"):
                    continue
                
                new_name = self._to_kebab_case(f)
                if new_name != f:
                    old_path = Path(root) / f
                    new_path = Path(root) / new_name
                    
                    if new_path.exists():
                        print(f"   [SKIP] Collision: {new_name} already exists.")
                        continue
                        
                    print(f"   [RENAME] {f} -> {new_name}")
                    shutil.move(str(old_path), str(new_path))
                    self.rename_map[f] = new_name

        # Phase B: Update all references globally
        if self.rename_map:
            self._update_all_references()

    def _update_all_references(self):
        """Updates all links in all files based on the rename map."""
        print(f"Repair: Updating global references for {len(self.rename_map)} files...")
        
        for root, dirs, files in os.walk(self.root_dir):
            if ".git" in root or "node_modules" in root:
                continue
                
            for f in files:
                if not f.endswith(".md"):
                    continue
                    
                filepath = Path(root) / f
                content = filepath.read_text(encoding="utf-8")
                new_content = content
                
                # Simple string replacement for basenames in links
                for old_name, new_name in self.rename_map.items():
                    # Match both [text](path/old_name.md) and [text](old_name.md)
                    pattern = re.compile(re.escape(old_name))
                    new_content = pattern.sub(new_name, new_content)
                
                if new_content != content:
                    filepath.write_text(new_content, encoding="utf-8")
                    print(f"   [UPDATED] References in {filepath.relative_to(self.root_dir)}")

    def repair_links(self):
        """Heals broken relative links by searching for the target file in the project."""
        print(f"Repair: Healing broken links in {self.root_dir}...")
        
        for root, dirs, files in os.walk(self.root_dir):
            if ".git" in root or "node_modules" in root:
                continue
                
            for f in files:
                if not f.endswith(".md"):
                    continue
                    
                filepath = Path(root) / f
                content = filepath.read_text(encoding="utf-8")
                new_content = content
                
                matches = list(self.LINK_REGEX.finditer(content))
                for match in matches:
                    text, target, anchor = match.groups()
                    if target.startswith(("http", "/")): continue
                    
                    target_path = (filepath.parent / target).resolve()
                    if not target_path.exists():
                        # Try to find the file elsewhere
                        healed_rel_path = self._search_file(filepath, target)
                        if healed_rel_path:
                            old_link = f"[{text}]({target}{anchor or ''})"
                            new_link = f"[{text}]({healed_rel_path}{anchor or ''})"
                            new_content = new_content.replace(old_link, new_link)
                            print(f"   [HEALED] {filepath.name}: {target} -> {healed_rel_path}")

                if new_content != content:
                    filepath.write_text(new_content, encoding="utf-8")

    def _search_file(self, current_file: Path, target_name: str) -> str:
        """Finds a file by name and returns relative path from current_file."""
        target_base = os.path.basename(target_name)
        for root, _, files in os.walk(self.root_dir):
            if target_base in files:
                found_path = Path(root) / target_base
                return os.path.relpath(found_path, current_file.parent)
        return None

if __name__ == "__main__":
    import sys
    engine = AutoRepairEngine(Path("."))
    engine.repair_naming()
    engine.repair_links()
