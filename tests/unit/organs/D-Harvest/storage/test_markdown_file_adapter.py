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
# Test Markdown File Adapter ≡ Test
# 内涵 ≝ {Test, Markdown, File, Adapter}
# 外延 ≝ {e | e ∈ D-Harvest ∧ implements(e, TestMarkdownFileAdapter)}
# 功能 ⊢ {Test_Markdown, Markdown_File, File_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# -*-
"""
单元测试: MarkdownFileStorageAdapter

测试覆盖:
- ISC-31: store_knowledge正确写入Markdown文件
- ISC-32: frontmatter元数据格式正确
- ISC-33: 去重功能正常工作
"""

import tempfile
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from organs.D_Harvest.storage.markdown_file_adapter import (
    MarkdownFileStorageAdapter,
    get_markdown_storage_adapter,
)


@pytest.fixture
def temp_knowledge_dir():
    """临时knowledge目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def adapter(temp_knowledge_dir):
    """MarkdownFileStorageAdapter实例"""
    return MarkdownFileStorageAdapter(temp_knowledge_dir)


@pytest.mark.asyncio
async def test_store_knowledge_writes_markdown_file(adapter, temp_knowledge_dir):
    """测试store_knowledge正确写入Markdown文件"""
    uri = "https://example.com/article"
    title = "Test Article"
    body = "This is a test article body."

    result = await adapter.store_knowledge(
        uri=uri,
        title=title,
        body=body,
        metadata={"tags": ["test"]},
        category="research",
        subcategory="general",
    )

    # 验证文件路径返回
    assert result is not None
    assert result.exists()
    assert result.suffix == ".md"

    # 验证文件内容包含frontmatter和正文
    content = result.read_text(encoding="utf-8")
    assert "---" in content
    assert "# Test Article" in content
    assert "This is a test article body." in content


@pytest.mark.asyncio
async def test_frontmatter_format_correct(adapter, temp_knowledge_dir):
    """测试frontmatter元数据格式正确"""
    uri = "https://example.com/test"
    title = "Frontmatter Test"
    body = "Content here"

    await adapter.store_knowledge(
        uri=uri,
        title=title,
        body=body,
        metadata={"custom_field": "custom_value"},
        category="agent",
        subcategory="theory",
    )

    # 读取生成的文件
    md_file = list(temp_knowledge_dir.rglob("*.md"))[0]
    content = md_file.read_text(encoding="utf-8")

    # 验证frontmatter字段
    assert "来源:" in content
    assert "tags:" in content
    assert "date:" in content
    assert "url:" in content
    assert "hash:" in content
    assert "custom_field:" in content


@pytest.mark.asyncio
async def test_duplicate_detection_works(adapter, temp_knowledge_dir):
    """测试去重功能正常工作"""
    uri = "https://example.com/duplicate"
    title = "Duplicate Test"
    body = "Same content"

    # 第一次存储应该成功
    result1 = await adapter.store_knowledge(
        uri=uri,
        title=title,
        body=body,
        category="research",
    )
    assert result1 is not None

    # 第二次存储相同内容应该返回None(去重)
    result2 = await adapter.store_knowledge(
        uri=uri,
        title=title,
        body=body,
        category="research",
    )
    assert result2 is None


@pytest.mark.asyncio
async def test_category_directory_creation(adapter, temp_knowledge_dir):
    """测试分类目录自动创建"""
    await adapter.store_knowledge(
        uri="https://example.com/test",
        title="Category Test",
        body="Content",
        category="skills",
        subcategory="practice",
    )

    # 验证目录结构
    expected_dir = temp_knowledge_dir / "02-skills" / "practice"
    assert expected_dir.exists()
    assert (expected_dir / ".md").exists() or any(expected_dir.glob("*.md"))


@pytest.mark.asyncio
async def test_filename_generation_uniqueness(adapter, temp_knowledge_dir):
    """测试文件名唯一性保证"""
    uri = "https://example.com/unique"
    title = "Unique Test"

    # 存储两次相同标题
    result1 = await adapter.store_knowledge(
        uri=uri + "1",
        title=title,
        body="Content 1",
    )
    result2 = await adapter.store_knowledge(
        uri=uri + "2",
        title=title,
        body="Content 2",
    )

    # 验证文件名不同(时间戳不同)
    assert result1 is not None
    assert result2 is not None
    assert result1.name != result2.name


@pytest.mark.asyncio
async def test_downstream_callback_triggered():
    """测试下游回调被正确触发"""
    with tempfile.TemporaryDirectory() as tmpdir:
        callback_mock = AsyncMock()

        adapter = MarkdownFileStorageAdapter(
            Path(tmpdir),
            downstream_callback=callback_mock,
        )

        await adapter.store_knowledge(
            uri="https://example.com/callback",
            title="Callback Test",
            body="Content",
        )

        # 验证回调被调用
        callback_mock.assert_called_once()


def test_get_markdown_storage_adapter():
    """测试工厂函数"""
    with tempfile.TemporaryDirectory() as tmpdir:
        adapter = get_markdown_storage_adapter(Path(tmpdir))
        assert isinstance(adapter, MarkdownFileStorageAdapter)
        assert adapter.knowledge_root == Path(tmpdir)


@pytest.mark.asyncio
async def test_chinese_filename_handling(adapter, temp_knowledge_dir):
    """测试中文文件名处理"""
    await adapter.store_knowledge(
        uri="https://example.com/中文",
        title="中文标题测试",
        body="内容",
    )

    # 验证文件创建成功
    md_files = list(temp_knowledge_dir.rglob("*.md"))
    assert len(md_files) == 1
    assert md_files[0].exists()


@pytest.mark.asyncio
async def test_safe_filename_generation(adapter):
    """测试安全文件名生成(特殊字符处理)"""
    await adapter.store_knowledge(
        uri="https://example.com/special",
        title="Test: With/Special\\Chars",
        body="Content",
    )

    # 验证文件名中不包含特殊字符
    md_files = list(adapter.knowledge_root.rglob("*.md"))
    assert len(md_files) == 1
    assert ":" not in md_files[0].name
    assert "/" not in md_files[0].name
    assert "\\" not in md_files[0].name
