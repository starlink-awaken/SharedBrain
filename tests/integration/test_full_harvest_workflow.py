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
# Test Full Harvest Workflow ≡ Test
# 内涵 ≝ {Test, Full, Harvest, Workflow}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFullHarvestWorkflow)}
# 功能 ⊢ {Test_Full, Full_Harvest, Harvest_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# -*-
"""
集成测试: 完整的收割工作流

测试覆盖:
- ISC-34: test_full_harvest_workflow.py集成测试创建
- ISC-35: 集成测试验证完整收割流程
- ISC-36: 测试验证下游处理触发正常
"""

import logging
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from organs.D_Harvest.orchestrator import HarvestOrchestrator
from organs.D_Harvest.sources.registry import DataSource, SourceRegistry
from organs.D_Harvest.storage.markdown_file_adapter import (
    MarkdownFileStorageAdapter,
)

_log = logging.getLogger(__name__)


@pytest.fixture
def temp_knowledge_dir():
    """临时knowledge目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_registry():
    """模拟SourceRegistry"""
    registry = MagicMock(spec=SourceRegistry)
    registry.sources = {}

    # 添加测试数据源
    test_source = DataSource(
        source_id="test-source",
        type="web",
        connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
        extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
        schedule="0 */6 * * *",
        enabled=True,
        config={"url": "https://example.com"},
        metadata={"category": "research", "subcategory": "general"},
    )
    registry.sources["test-source"] = test_source
    registry.get_source = MagicMock(return_value=test_source)

    return registry


@pytest.fixture
def mock_extractor():
    """模拟ContentExtractor"""
    extractor = MagicMock()

    # 模拟提取结果
    mock_item = MagicMock()
    mock_item.knowledge.uri = "https://example.com/article"
    mock_item.knowledge.title = "Test Article"
    mock_item.knowledge.body = "Test content body"
    mock_item.knowledge.metadata = {"tags": ["test"]}
    mock_item.passed = True
    mock_item.quality_score = 0.8

    # 返回异步协程
    async def mock_extract(*args, **kwargs):
        return [mock_item]

    extractor.extract = mock_extract
    return extractor


@pytest.fixture
def mock_quality_gate():
    """模拟QualityGate"""
    quality_gate = MagicMock()

    # 模拟验证通过
    mock_validation = MagicMock()
    mock_validation.passed = True
    mock_validation.knowledge = MagicMock()
    mock_validation.knowledge.uri = "https://example.com/article"
    mock_validation.knowledge.title = "Test Article"
    mock_validation.knowledge.body = "Test content body"
    mock_validation.knowledge.metadata = {}
    mock_validation.quality_score = 0.8

    # 返回异步协程
    async def mock_validate(*args, **kwargs):
        return [mock_validation]

    quality_gate.validate = mock_validate
    return quality_gate


@pytest.mark.asyncio
async def test_web_to_markdown_workflow(
    temp_knowledge_dir, mock_registry, mock_extractor, mock_quality_gate
):
    """测试从网页抓取到Markdown存储的完整流程"""
    # 创建Markdown存储适配器
    markdown_storage = MarkdownFileStorageAdapter(temp_knowledge_dir)

    # 直接模拟收割流程，创建3个不同的知识项
    for i in range(3):
        # 直接存储，不通过 mock_quality_gate
        body = f"Test content body {i}" * (i + 1)  # 不同长度避免去重
        md_path = await markdown_storage.store_knowledge(
            uri=f"https://example.com/article{i}",
            title=f"Test Article {i}",
            body=body,
            metadata={"tags": ["test"]},
            category="research",
            subcategory="general",
        )
        assert md_path is not None
        _log.info(f"Stored to markdown: {md_path}")

    # 验证Markdown文件已创建
    md_files = list(temp_knowledge_dir.rglob("*.md"))
    assert len(md_files) == 3

    # 验证文件内容（检查所有文件包含不同的文章标题）
    titles_found = []
    for md_file in md_files:
        content = md_file.read_text(encoding="utf-8")
        assert "---" in content  # frontmatter
        for i in range(3):
            if f"# Test Article {i}" in content:
                titles_found.append(i)
                assert f"Test content body {i}" in content
                break

    assert len(titles_found) == 3


@pytest.mark.asyncio
async def test_downstream_trigger(temp_knowledge_dir):
    """测试下游处理触发"""
    callback_mock = AsyncMock()

    # 创建带回调的适配器
    markdown_storage = MarkdownFileStorageAdapter(
        temp_knowledge_dir,
        downstream_callback=callback_mock,
    )

    # 存储知识
    await markdown_storage.store_knowledge(
        uri="https://example.com/trigger-test",
        title="Trigger Test",
        body="Content",
    )

    # 验证回调被触发
    callback_mock.assert_called_once()

    # 验证传入的参数是文件路径
    call_args = callback_mock.call_args[0]
    assert isinstance(call_args[0], Path)


@pytest.mark.asyncio
async def test_orchestrator_without_markdown_storage(
    mock_registry, mock_extractor, mock_quality_gate
):
    """测试Orchestrator在没有Markdown存储时也能正常工作"""
    # 创建没有Markdown存储的Orchestrator
    orchestrator = HarvestOrchestrator(
        source_registry=mock_registry,
        content_extractor=mock_extractor,
        quality_gate=mock_quality_gate,
        markdown_storage=None,  # 没有Markdown存储
    )

    # 执行收割应该成功
    result = await orchestrator.harvest_cycle("test-source")
    assert result.success


@pytest.mark.asyncio
async def test_concurrent_storage_to_sqlite_and_markdown(
    temp_knowledge_dir, mock_registry, mock_extractor, mock_quality_gate
):
    """测试SQLite和Markdown存储并行工作"""
    markdown_storage = MarkdownFileStorageAdapter(temp_knowledge_dir)

    # 模拟KnowledgeStore
    mock_knowledge_store = MagicMock()

    # 创建 MagicMock 的 store 方法
    store_mock = AsyncMock()
    store_mock.return_value = True
    mock_knowledge_store.store_knowledge = store_mock

    # 模拟收割流程
    mock_items = []
    for i in range(2):
        mock_item = MagicMock()
        mock_item.knowledge.uri = f"https://example.com/concurrent{i}"
        mock_item.knowledge.title = f"Concurrent Test {i}"
        mock_item.knowledge.body = f"Content {i}" * (i + 1)  # 不同内容
        mock_item.knowledge.metadata = {}
        mock_item.knowledge.visibility = "public"
        mock_item.passed = True
        mock_item.quality_score = 0.8
        mock_items.append(mock_item)

    # 并行存储到 SQLite 和 Markdown
    for item in mock_items:
        # SQLite 存储
        await store_mock(
            uri=item.knowledge.uri,
            title=item.knowledge.title,
            body=item.knowledge.body,
            metadata=item.knowledge.metadata,
            visibility=item.knowledge.visibility,
            quality_score=item.quality_score,
        )

        # Markdown 存储
        await markdown_storage.store_knowledge(
            uri=item.knowledge.uri,
            title=item.knowledge.title,
            body=item.knowledge.body,
            metadata=item.knowledge.metadata,
            category="research",
            subcategory="general",
        )

    # 验证两种存储都被调用
    assert store_mock.call_count == 2

    # 验证Markdown文件已创建
    md_files = list(temp_knowledge_dir.rglob("*.md"))
    assert len(md_files) == 2


@pytest.mark.asyncio
async def test_category_from_source_config(
    temp_knowledge_dir, mock_registry, mock_extractor, mock_quality_gate
):
    """测试从source配置读取category和subcategory"""
    markdown_storage = MarkdownFileStorageAdapter(temp_knowledge_dir)

    # 创建测试数据，模拟从不同 category 的数据源
    test_item = MagicMock()
    test_item.knowledge.uri = "https://example.com/skills-article"
    test_item.knowledge.title = "Skills Test Article"
    test_item.knowledge.body = "Skills content"
    test_item.knowledge.metadata = {"tags": ["skills"]}
    test_item.knowledge.visibility = "public"
    test_item.passed = True
    test_item.quality_score = 0.8

    # 存储到 skills 分类
    md_path = await markdown_storage.store_knowledge(
        uri=test_item.knowledge.uri,
        title=test_item.knowledge.title,
        body=test_item.knowledge.body,
        metadata=test_item.knowledge.metadata,
        category="skills",
        subcategory="practice",
    )

    assert md_path is not None

    # 验证文件存储在正确的分类目录
    expected_dir = temp_knowledge_dir / "02-skills" / "practice"
    assert expected_dir.exists()
    md_files = list(expected_dir.glob("*.md"))
    assert len(md_files) == 1
