from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Storage Service ≡ Service
# 内涵 ≝ {Storage, Service}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, StorageService)}
# 功能 ⊢ {Storage_Service, Init_Storage, Validate_Service}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
"""
SharedBrain 存储服务

负责知识文件的存储、索引和版本管理。
"""


import hashlib
import json
from datetime import datetime
from pathlib import Path

from nucleus.Z_Spore.interfaces.memory_sovereignty import MemorySovereigntyContext

try:
    import frontmatter
except ImportError:  # pragma: no cover - optional dependency for file IO paths only
    frontmatter = None


class StorageService:
    """知识存储服务"""

    def __init__(self, knowledge_dir: str = "knowledge") -> None:
        self.knowledge_dir = Path(knowledge_dir)
        self.meta_dir = self.knowledge_dir / "_meta"
        self.raw_dir = self.knowledge_dir / "_raw"

        # 确保目录存在
        self.meta_dir.mkdir(parents=True, exist_ok=True)
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    def save_article(
        self,
        content: str,
        title: str,
        source: str,
        source_type: str,
        category: str,
        tags: list[str],
        author: str = "",
        raw_html: str = ""
    ) -> str:
        """
        保存文章到知识库

        Args:
            content: Markdown内容
            title: 文章标题
            source: 来源URL
            source_type: 来源类型 (zhihu/wechat/github)
            category: 分类
            tags: 标签列表
            author: 作者
            raw_html: 原始HTML（可选）

        Returns:
            保存的文件路径
        """
        if frontmatter is None:
            raise RuntimeError("frontmatter dependency is required for save_article")

        # 生成文件名（基于标题的slug）
        slug = self._generate_slug(title)
        filename = f"{slug}.md"
        filepath = self.knowledge_dir / source_type / category / filename

        # 确保分类目录存在
        filepath.parent.mkdir(parents=True, exist_ok=True)

        # 生成嵌入ID
        embedding_id = hashlib.md5(source.encode()).hexdigest()

        # Frontmatter 元数据
        post = frontmatter.Post(content)
        post.metadata = {
            "title": title,
            "source": source,
            "source_type": source_type,
            "category": category,
            "tags": tags,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "collected": datetime.now().isoformat(),
            "author": author,
            "embedding_id": embedding_id
        }

        # 写入文件
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(frontmatter.dumps(post))

        # 保存原始HTML（如果提供）
        if raw_html:
            raw_path = self.raw_dir / source_type / f"{slug}.html"
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            with open(raw_path, "w", encoding="utf-8") as f:
                f.write(raw_html)

        # 更新索引
        self._update_index(filepath, post.metadata)

        return str(filepath)

    def load_article(self, filepath: str) -> dict:
        """加载文章内容"""
        if frontmatter is None:
            raise RuntimeError("frontmatter dependency is required for load_article")

        with open(filepath, encoding="utf-8") as f:
            post = frontmatter.load(f)

        return {
            "metadata": post.metadata,
            "content": post.content
        }

    def search_by_tag(self, tag: str) -> list[str]:
        """按标签搜索文章"""
        index = self._load_index()
        results = []

        for filepath, meta in index.items():
            if tag in meta.get("tags", []):
                results.append(filepath)

        return results

    def get_stats(self, context: MemorySovereigntyContext | None = None) -> dict:
        """获取知识库统计信息"""
        index = self._load_index()
        visible_entries = (
            {
                filepath: meta
                for filepath, meta in index.items()
                if self._is_entry_visible(filepath, meta, context)
            }
            if context is not None
            else index
        )

        stats = {
            "total_articles": len(visible_entries),
            "by_source": {},
            "by_category": {},
            "by_tag": {},
            "last_updated": datetime.now().isoformat()
        }

        for meta in visible_entries.values():
            # 按来源统计
            source = meta.get("source_type", "unknown")
            stats["by_source"][source] = stats["by_source"].get(source, 0) + 1

            category = meta.get("category", "unknown")
            stats["by_category"][category] = stats["by_category"].get(category, 0) + 1

            # 按标签统计
            for tag in meta.get("tags", []):
                stats["by_tag"][tag] = stats["by_tag"].get(tag, 0) + 1

        # 保存统计信息
        with open(self.meta_dir / "stats.json", "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)

        if context is not None:
            stats["sovereignty_context"] = context.to_dict()

        return stats

    def _generate_slug(self, title: str) -> str:
        """生成URL友好的文件名"""
        # 简化实现，实际可用更复杂的slugify
        slug = title.lower()[:50]
        slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in slug)
        return slug

    def _load_index(self) -> dict:
        """加载索引文件"""
        index_path = self.meta_dir / "index.json"

        if index_path.exists():
            with open(index_path, encoding="utf-8") as f:
                return json.load(f)

        return {}

    def _update_index(self, filepath: Path, metadata: dict[str, object]) -> None:
        """更新索引文件"""
        index = self._load_index()
        index[str(filepath.relative_to(self.knowledge_dir))] = metadata

        with open(self.meta_dir / "index.json", "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)

    def _is_entry_visible(
        self,
        filepath: str,
        metadata: dict,
        context: MemorySovereigntyContext | None,
    ) -> bool:
        """Return whether an indexed entry is visible to the current sovereignty context."""
        if context is None:
            return True

        owner_id = str(metadata.get("owner_id", ""))
        governance_scope = str(metadata.get("governance_scope", ""))
        if governance_scope:
            return context.can_access(
                owner_id=owner_id,
                governance_scope=governance_scope,
            )

        for scope in context.visible_scopes():
            if scope and (filepath.startswith(f"{scope}/") or f"/{scope}/" in filepath):
                return True

        return owner_id == context.owner_id if owner_id else True
