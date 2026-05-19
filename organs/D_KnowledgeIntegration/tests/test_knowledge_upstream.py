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
# Test Knowledge Upstream ≡ Test
# 内涵 ≝ {Test, Knowledge, Upstream}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestKnowledgeUpstream)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Upstream, Upstream_Init}
# =============================================================================

"""测试 knowledge 目录作为数据上游"""
from pathlib import Path

import pytest


class TestKnowledgeUpstream:
    """测试 knowledge 目录作为数据上游"""

    def test_knowledge_directory_exists(self) -> None:
        """测试 knowledge 目录存在"""
        knowledge_root = Path("/Volumes/Work/Workspace/SharedBrain/knowledge")
        assert knowledge_root.exists()
        assert knowledge_root.is_dir()

    def test_knowledge_structure(self) -> None:
        """测试知识目录结构"""
        knowledge_root = Path("/Volumes/Work/Workspace/SharedBrain/knowledge")

        # 检查主要分类目录
        expected_dirs = [
            "00-meta", "01-agent", "02-skills", "03-harness",
            "04-memory", "05-context", "06-models", "07-tools"
        ]

        for dir_name in expected_dirs:
            dir_path = knowledge_root / dir_name
            assert dir_path.exists(), f"目录 {dir_name} 不存在"
            assert dir_path.is_dir()

    def test_knowledge_files_exist(self) -> None:
        """测试知识文件存在"""
        knowledge_root = Path("/Volumes/Work/Workspace/SharedBrain/knowledge")

        # 统计 MD 文件数量
        md_files = list(knowledge_root.rglob("*.md"))
        assert len(md_files) > 50, "知识文件数量不足"

        # 排除 meta 目录
        content_files = [f for f in md_files if "00-meta" not in str(f)]
        assert len(content_files) > 40, "内容文件数量不足"

    def test_knowledge_file_format(self) -> None:
        """测试知识文件格式"""
        import frontmatter

        knowledge_root = Path("/Volumes/Work/Workspace/SharedBrain/knowledge")

        # 检查几个示例文件
        sample_files = [
            "02-skills/theory/anthropic_skills_essence.md",
            "03-harness/theory/harness_engineering_essence.md",
            "04-memory/architecture/four_layer_arch.md"
        ]

        for file_path in sample_files:
            full_path = knowledge_root / file_path
            if full_path.exists():
                # 尝试解析 frontmatter
                post = frontmatter.load(full_path)
                assert isinstance(post.metadata, dict)
                assert len(post.content) > 0

    def test_knowledge_index_exists(self) -> None:
        """测试知识索引文件存在"""
        knowledge_root = Path("/Volumes/Work/Workspace/SharedBrain/knowledge")

        index_file = knowledge_root / "00-meta" / "NEW_INDEX.md"
        assert index_file.exists()

        readme_file = knowledge_root / "00-meta" / "README.md"
        assert readme_file.exists()

    def test_knowledge_categorization(self) -> None:
        """测试知识分类完整性"""
        knowledge_root = Path("/Volumes/Work/Workspace/SharedBrain/knowledge")

        # 检查每个分类都有文件
        categories = [
            "01-agent", "02-skills", "03-harness", "04-memory"
        ]

        for category in categories:
            category_path = knowledge_root / category
            files = list(category_path.rglob("*.md"))
            assert len(files) > 0, f"分类 {category} 没有文件"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
