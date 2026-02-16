"""
Mnemosyne 2.0: Memory Shards Implementation.
Location: 08-infrastructure/02-systems/mnemosyne/shards.py
Description: Manages distributed memory shards (Coding, Governance, World, Personal).
"""

import os
from pathlib import Path
from typing import List, Dict, Optional


class MemoryShard:
    def __init__(self, name: str, root_dir: Path):
        self.name = name
        self.path = root_dir / "07-memory/02-knowledge" / name.lower()
        self._ensure_exists()

    def _ensure_exists(self):
        if not self.path.exists():
            print(f"[Mnemosyne] Creating shard directory: {self.path}")
            self.path.mkdir(parents=True, exist_ok=True)

    def store(self, title: str, content: str, tags: List[str] = []):
        """Store a memory item (Markdown file)."""
        filename = f"{title.lower().replace(' ', '-')}.md"
        filepath = self.path / filename

        # Simple frontmatter generation
        frontmatter = f"---\nType: Knowledge\nShard: {self.name}\nTags: {tags}\n---\n\n"

        with open(filepath, "w") as f:
            f.write(frontmatter + content)
        print(f"[Mnemosyne] Stored '{title}' in {self.name} Shard.")

    def retrieve(self, query: str) -> List[str]:
        """Simple keyword retrieval."""
        results = []
        for file in self.path.glob("*.md"):
            try:
                with open(file, "r") as f:
                    content = f.read()
                    if query.lower() in content.lower():
                        results.append(file.name)
            except Exception:
                continue
        return results


class CodingShard(MemoryShard):
    def __init__(self, root_dir: Path):
        super().__init__("Coding", root_dir)


class GovernanceShard(MemoryShard):
    def __init__(self, root_dir: Path):
        super().__init__("Governance", root_dir)


class WorldShard(MemoryShard):
    def __init__(self, root_dir: Path):
        super().__init__("World", root_dir)


class PersonalShard(MemoryShard):
    def __init__(self, root_dir: Path):
        super().__init__("Personal", root_dir)


class ShardManager:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.shards = {
            "coding": CodingShard(self.root_dir),
            "governance": GovernanceShard(self.root_dir),
            "world": WorldShard(self.root_dir),
            "personal": PersonalShard(self.root_dir),
        }

    def get_shard(self, name: str) -> Optional[MemoryShard]:
        return self.shards.get(name.lower())

    def store(self, shard_name: str, title: str, content: str, tags: List[str] = []):
        shard = self.get_shard(shard_name)
        if shard:
            shard.store(title, content, tags)
        else:
            print(f"[Mnemosyne] Error: Shard '{shard_name}' not found.")
