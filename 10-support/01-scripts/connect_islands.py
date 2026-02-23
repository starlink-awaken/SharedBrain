import os
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple

class IslandConnector:
    """
    IslandConnector: Identifies orphaned documents and links them in parent indices.
    """
    def __init__(self, root_dir: str = "/Volumes/Model/Workspace/SharedBrain"):
        self.root_dir = Path(root_dir)
        self.ignored_dirs = {
            ".git", ".venv", "venv", "node_modules", "__pycache__", ".brain", ".smart-env", 
            ".claude", ".serena", ".idea", ".vscode", ".pytest_cache", ".ruff_cache",
            "09-output", "99-backup", "Archive", "backups"
        }

    def run(self):
        print(f"🏝️  Scanning for orphaned documents in {self.root_dir}...")
        
        all_md_files = self._get_all_md_files()
        print(f"   Found {len(all_md_files)} markdown files.")
        
        # Build incoming links map
        in_links = {f: set() for f in all_md_files}
        
        for f in all_md_files:
            links = self._extract_links(f)
            for link in links:
                if link in in_links:
                    if link != f: # Ignore self-links
                        in_links[link].add(f)

        orphans = [f for f, sources in in_links.items() if not sources]
        print(f"   Detected {len(orphans)} orphaned files (islands).")

        for orphan in orphans:
            self._link_orphan(orphan)

        print("✨ Island connection complete.")

    def _get_all_md_files(self) -> List[Path]:
        md_files = []
        for root, dirs, files in os.walk(self.root_dir):
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
            root_path = Path(root)
            for f in files:
                if f.endswith(".md"):
                    md_files.append((root_path / f).resolve())
        return md_files

    def _extract_links(self, file_path: Path) -> Set[Path]:
        links = set()
        try:
            content = file_path.read_text(encoding="utf-8")
            # Match standard markdown links [text](path)
            matches = re.findall(r'\[.*?\]\((.*?)\)', content)
            for m in matches:
                # Remove anchors and queries
                clean_path = m.split("#")[0].split("?")[0]
                if not clean_path: continue
                
                # Resolve relative path
                try:
                    resolved = (file_path.parent / clean_path).resolve()
                    links.add(resolved)
                except:
                    continue
        except:
            pass
        return links

    def _link_orphan(self, orphan_path: Path):
        """Attempts to add a link to the orphan in its parent's INDEX.md."""
        parent_dir = orphan_path.parent
        index_file = parent_dir / "INDEX.md"
        
        if not index_file.exists():
            # Try grandparent
            index_file = parent_dir.parent / "INDEX.md"
            if not index_file.exists():
                return

        try:
            content = index_file.read_text(encoding="utf-8")
            rel_to_index = orphan_path.relative_to(index_file.parent)
            
            # Check if already linked
            if str(rel_to_index) in content:
                return

            print(f"🔗 Linking {orphan_path.name} in {index_file.relative_to(self.root_dir)}")
            
            # Find STRUCTURE section or just append
            if "## STRUCTURE" in content:
                parts = content.split("## STRUCTURE", 1)
                new_link = f"- [**{orphan_path.name}**](./{rel_to_index})\n"
                # Insert after the header line
                rest = parts[1].strip()
                if rest:
                    new_content = f"{parts[0]}## STRUCTURE\n{new_link}{rest}"
                else:
                    new_content = f"{parts[0]}## STRUCTURE\n{new_link}"
                index_file.write_text(new_content, encoding="utf-8")
            else:
                with open(index_file, "a", encoding="utf-8") as f:
                    f.write(f"\n## RELATED\n- [**{orphan_path.name}**](./{rel_to_index})\n")
        except Exception as e:
            print(f"⚠️ Failed to link {orphan_path.name}: {e}")

if __name__ == "__main__":
    IslandConnector().run()
