---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Knowledge 自动收割与持久化存储池 - 实施方案

## Context

用户希望创建一个完整的工作流系统，能够：
1. **定时或人工触发**：支持 cron 定时任务和手动触发
2. **从特定网址抓取知识**：支持多个 URL 来源
3. **存储到 docs/docs/knowledge/ 目录**：以 Markdown 格式持久化
4. **执行下游工作**：自动触发 D_KnowledgeIntegration 处理
5. **持久化知识存储池**：可持续积累和更新的知识库

## 问题分析

现有 D-Harvest 系统具备完整的收割能力，但存在以下差距：
- D-Harvest 当前存储到 SQLite (`.omc/store/knowledge.db`)，而非 Markdown 文件
- 缺少 Markdown 文件写入适配器
- 缺少与 docs/docs/knowledge/ 目录的集成
- 缺少自动触发下游处理的机制

## 架构设计

### 数据流图

```
┌─────────────────────────────────────────────────────────────────────┐
│                        调度层 (Scheduling)                         │
│  HarvestScheduler (once/interval/event) + CLI 手动触发             │
└────────────────────────────────────┬────────────────────────────────┘
                                     │
┌────────────────────────────────────▼────────────────────────────────┐
│                        收割层 (Harvest)                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │ Web URLs     │  │ API Sources  │  │ File Sources │             │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘             │
│         │                 │                 │                       │
│  ┌──────▼─────────────────▼─────────────────▼───────┐             │
│  │   HarvestOrchestrator (编排层)                  │             │
│  │   - 重试策略                                    │             │
│  │   - 去重检测                                    │             │
│  │   - 速率限制                                    │             │
│  │   - 故障恢复                                    │             │
│  └──────┬──────────────────────────────────────────┘             │
└─────────┼──────────────────────────────────────────────────────────┘
          │
┌─────────▼──────────────────────────────────────────────────────────┐
│                    提取层 (Extraction)                             │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  HtmlContentExtractor → StructuredKnowledge              │     │
│  │  - 标题提取                                             │     │
│  │  - 正文提取                                             │     │
│  │  - 元数据提取                                           │     │
│  └──────────────────────────────────────────────────────────┘     │
└─────────┼──────────────────────────────────────────────────────────┘
          │
┌─────────▼──────────────────────────────────────────────────────────┐
│                    质量门 (Quality Gate)                          │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  QualityGate (4 rules)                                   │     │
│  │  - 长度验证 (min_content_length)                         │     │
│  │  - 语言检测                                              │     │
│  │  - 结构完整性                                            │     │
│  │  - 编码验证                                              │     │
│  └──────────────────────────────────────────────────────────┘     │
└─────────┼──────────────────────────────────────────────────────────┘
          │
┌─────────▼──────────────────────────────────────────────────────────┐
│                 存储层 (Storage - NEW!)                            │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  MarkdownFileStorageAdapter (新建组件)                   │     │
│  │  - 写入 Markdown 文件到 docs/docs/knowledge/                       │     │
│  │  - 添加 frontmatter 元数据                               │     │
│  │  - 自动分类到 12 个主题目录                              │     │
│  │  - 生成唯一文件名                                        │     │
│  └──────────────────────────────────────────────────────────┘     │
└─────────┼──────────────────────────────────────────────────────────┘
          │
┌─────────▼──────────────────────────────────────────────────────────┐
│              下游处理层 (Downstream Processing)                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐  │
│  │ KnowledgeHarvester│  │ VectorIndexer   │  │ FactGraph       │  │
│  │ (读取 .md 文件)  │  │ (向量化)         │  │ Importer        │  │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬────────┘  │
│           │                     │                     │            │
│  ┌────────▼─────────────────────▼─────────────────────▼────────┐  │
│  │  Agent Workers (知识注入与使用)                             │  │
│  └─────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## 实施方案

### Phase 1: 创建 Markdown 文件存储适配器 (1-2 天)

**新建文件**: `organs/D-Harvest/storage/markdown_file_adapter.py`

```python
"""
Markdown 文件存储适配器
将收割的知识以 Markdown 格式存储到 docs/docs/knowledge/ 目录
"""
import frontmatter
from pathlib import Path
from datetime import UTC, datetime
from typing import Any
import hashlib

class MarkdownFileStorageAdapter:
    """Markdown 文件存储适配器"""

    def __init__(self, knowledge_root: Path):
        self.knowledge_root = knowledge_root
        self.categories = {
            "agent": "01-agent",
            "skills": "02-skills",
            "harness": "03-harness",
            "memory": "04-memory",
            "context": "05-context",
            "models": "06-models",
            "tools": "07-tools",
            "evaluation": "08-evaluation",
            "evolution": "09-evolution",
            "production": "10-production",
            "research": "11-research",
            "trends": "12-trends",
        }

    async def store_knowledge(
        self,
        uri: str,
        title: str,
        body: str,
        metadata: dict[str, Any] | None = None,
        category: str = "research",
        subcategory: str = "general"
    ) -> Path | None:
        """
        存储知识为 Markdown 文件

        Args:
            uri: 来源 URL
            title: 标题
            body: 正文内容
            metadata: 额外元数据
            category: 主分类 (agent/skills/harness/...)
            subcategory: 子分类 (theory/practice/...)

        Returns:
            文件路径，如果已存在则返回 None
        """
        # 1. 检查去重
        content_hash = self._compute_hash(title, body)
        if await self._exists(content_hash):
            return None

        # 2. 构建文件路径
        category_dir = self.categories.get(category, "12-trends")
        target_dir = self.knowledge_root / category_dir / subcategory
        target_dir.mkdir(parents=True, exist_ok=True)

        # 3. 生成文件名
        filename = self._generate_filename(title, uri)
        file_path = target_dir / filename

        # 4. 构建 frontmatter
        post_metadata = {
            "来源": self._extract_domain(uri),
            "tags": metadata.get("tags", [category]),
            "date": datetime.now(UTC).strftime("%Y-%m-%d"),
            "url": uri,
            "hash": content_hash,
        }

        # 5. 写入文件
        post = frontmatter.Post(body, **post_metadata)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(frontmatter.dumps(post))

        return file_path
```

### Phase 2: 集成到 HarvestOrchestrator (1 天)

**修改文件**: `organs/D-Harvest/orchestrator/__init__.py`

在 `HarvestOrchestrator` 类中添加 Markdown 存储支持：

```python
class HarvestOrchestrator:
    def __init__(
        self,
        # ... 现有参数
        markdown_storage: MarkdownFileStorageAdapter | None = None,
    ):
        # ... 现有初始化
        self.markdown_storage = markdown_storage

    async def harvest_cycle(self, source_id: str) -> HarvestResult:
        # ... 现有逻辑

        # 新增：同时存储到 Markdown 文件
        if self.markdown_storage and passed_items:
            for item in passed_items:
                try:
                    md_path = await self.markdown_storage.store_knowledge(
                        uri=item.knowledge.uri,
                        title=item.knowledge.title,
                        body=item.knowledge.body,
                        metadata=item.knowledge.metadata,
                        category=source_config.get("category", "research"),
                        subcategory=source_config.get("subcategory", "general")
                    )
                    if md_path:
                        _log.info(f"Stored to markdown: {md_path}")
                except Exception as e:
                    _log.warning(f"Failed to store markdown: {e}")

        return HarvestResult(...)
```

### Phase 3: 配置文件和数据源定义 (1 天)

**新建文件**: `organs/D-Harvest/sources/config/sources.yaml`

```yaml
sources:
  - source_id: "anthropic-blog"
    type: "web"
    enabled: true
    connector_class: "organs.D_Harvest.sources.connectors.web:WebSourceConnector"
    extractor_class: "organs.D_Harvest.extractors.html:HtmlContentExtractor"
    schedule: "0 */6 * * *"  # 每 6 小时
    config:
      url: "https://www.anthropic.com/blog"
      timeout: 30.0
      max_retries: 3
    metadata:
      category: "research"
      subcategory: "papers"
      priority: "high"

  - source_id: "github-skills"
    type: "api"
    enabled: true
    schedule: "0 0 * * *"  # 每天
    config:
      base_url: "https://api.github.com"
      endpoints: ["/repos/anthropics/anthropic-sdk-python/issues"]
    metadata:
      category: "skills"
      subcategory: "practice"
```

### Phase 4: CLI 命令扩展 (1 天)

**新建文件**: `bin/bos_cli/harvest.py`

```python
"""
知识收割 CLI 命令
"""
import click
from pathlib import Path

@click.group()
def harvest():
    """知识收割命令"""
    pass

@harvest.command()
@click.option("--source", "-s", help="指定数据源 ID")
@click.option("--all", "-a", is_flag=True, help="收割所有启用的数据源")
@click.option("--interval", "-i", type=int, help="定时收割间隔（分钟）")
def run(source, all, interval):
    """运行知识收割任务"""
    from organs.D_Harvest.organs.harvest_scheduler import HarvestScheduler
    from organs.D_Harvest.sources.registry import SourceRegistry
    from organs.D_Harvest.storage.markdown_file_adapter import MarkdownFileStorageAdapter

    # 初始化组件
    registry = SourceRegistry()
    markdown_storage = MarkdownFileStorageAdapter(Path("docs/docs/knowledge/"))
    scheduler = HarvestScheduler(registry, markdown_storage=markdown_storage)

    if interval:
        # 定时模式
        click.echo(f"启动定时收割，间隔: {interval} 分钟")
        scheduler.start_interval_jobs(interval_minutes=interval)
    elif all:
        # 手动触发所有源
        click.echo("收割所有启用的数据源...")
        results = scheduler.run_once_all()
        _print_results(results)
    elif source:
        # 手动触发单个源
        click.echo(f"收割数据源: {source}")
        result = scheduler.run_once(source)
        _print_results({source: result})

@harvest.command()
def status():
    """显示收割状态"""
    from organs.D_Harvest.organs.harvest_scheduler import HarvestScheduler

    scheduler = HarvestScheduler()
    jobs = scheduler.get_all_jobs()

    click.echo("收割任务状态:")
    click.echo("-" * 60)
    for job in jobs:
        status_icon = "✓" if job["enabled"] else "✗"
        click.echo(f"  {status_icon} {job['job_id']}")
        click.echo(f"      类型: {job['schedule']}")
        click.echo(f"      状态: {job['status']}")
        if job["last_run"]:
            click.echo(f"      上次运行: {job['last_run']}")
```

### Phase 5: 下游集成触发 (1-2 天)

**修改文件**: `organs/D_Harvest/storage/markdown_file_adapter.py`

添加存储后钩子：

```python
class MarkdownFileStorageAdapter:
    def __init__(self, knowledge_root: Path, downstream_callback: Callable | None = None):
        # ...
        self.downstream_callback = downstream_callback

    async def store_knowledge(self, ...) -> Path | None:
        # ... 存储逻辑

        # 触发下游处理
        if self.downstream_callback:
            await self.downstream_callback(file_path)

        return file_path
```

**新建文件**: `organs/D_Harvest/integration/downstream_trigger.py`

```python
"""
下游处理触发器
在 Markdown 文件写入后触发 D_KnowledgeIntegration 处理
"""
from pathlib import Path
from organs.D_KnowledgeIntegration.organs.knowledge_harvester import KnowledgeHarvester
from organs.D_KnowledgeIntegration.services.vector_search_adapter import VectorSearchAdapter

async def trigger_downstream_processing(md_file_path: Path):
    """
    触发下游处理流程

    Args:
        md_file_path: 新写入的 Markdown 文件路径
    """
    # 1. 重新收割知识文件（更新索引）
    harvester = KnowledgeHarvester(Path("docs/docs/knowledge/"))
    articles = harvester.harvest()

    # 2. 更新向量索引
    adapter = VectorSearchAdapter()
    # TODO: 实现增量索引更新

    # 3. 通知 FactGraph 更新
    # TODO: 触发 FactGraph 增量导入

    logging.info(f"Downstream processing triggered for: {md_file_path}")
```

### Phase 6: 测试与验证 (1-2 天)

**新建文件**: `tests/integration/test_full_harvest_workflow.py`

```python
"""
完整的收割工作流测试
"""
import pytest
from pathlib import Path
from organs.D_Harvest.storage.markdown_file_adapter import MarkdownFileStorageAdapter
from organs.D_Harvest.orchestrator import HarvestOrchestrator

@pytest.mark.asyncio
async def test_web_to_markdown_workflow():
    """测试从网页抓取到 Markdown 存储的完整流程"""
    # 1. 初始化组件
    markdown_storage = MarkdownFileStorageAdapter(Path("docs/docs/knowledge/"))
    orchestrator = HarvestOrchestrator(
        source_registry=registry,
        content_extractor=extractor,
        quality_gate=quality,
        markdown_storage=markdown_storage,
    )

    # 2. 执行收割
    result = await orchestrator.harvest_cycle("test-source")

    # 3. 验证
    assert result.success
    assert result.items_count > 0

    # 4. 验证文件存在
    md_files = list(Path("docs/docs/knowledge/").rglob("*.md"))
    assert len(md_files) > 0

@pytest.mark.asyncio
async def test_downstream_trigger():
    """测试下游处理触发"""
    # 测试 Markdown 写入后是否正确触发下游处理
    pass
```

## 关键文件清单

### 新建文件
1. `organs/D-Harvest/storage/markdown_file_adapter.py` - Markdown 存储适配器
2. `organs/D-Harvest/integration/downstream_trigger.py` - 下游处理触发器
3. `organs/D-Harvest/sources/config/sources.yaml` - 数据源配置
4. `bin/bos_cli/harvest.py` - CLI 命令
5. `tests/integration/test_full_harvest_workflow.py` - 集成测试

### 修改文件
1. `organs/D-Harvest/orchestrator/__init__.py` - 添加 Markdown 存储支持
2. `bin/bos_cli/main.py` - 注册 harvest 命令组

### 复用现有组件
1. `organs/D-Harvest/organs/harvest_scheduler.py` - 调度器
2. `organs/D-Harvest/orchestrator/__init__.py` - 编排器
3. `organs/D-Harvest/sources/connectors/web.py` - Web 连接器
4. `organs/D-Harvest/extractors/html_extractor.py` - HTML 提取器
5. `organs/D-Harvest/quality/gate.py` - 质量门
6. `organs/D_KnowledgeIntegration/services/context_injector.py` - 上下文注入

## CLI 使用示例

```bash
# 手动收割单个源
bos harvest run --source anthropic-blog

# 手动收割所有源
bos harvest run --all

# 定时收割（每 30 分钟）
bos harvest run --all --interval 30

# 查看收割状态
bos harvest status

# 查看知识统计
bos knowledge stats

# 查看 FactGraph 健康
bos knowledge health
```

## 验证步骤

1. **单元测试**: 测试 Markdown 存储适配器的各个功能
2. **集成测试**: 测试完整的收割流程
3. **端到端测试**: 从网页抓取到下游处理的完整链路
4. **性能测试**: 验证并发收割和大规模数据处理
5. **故障恢复测试**: 验证检查点恢复机制

## 预期效果

- ✅ 支持 cron 定时任务和手动触发
- ✅ 从多个 URL/API 来源抓取知识
- ✅ 自动存储到 docs/docs/knowledge/ 目录的对应分类
- ✅ 自动触发下游 D_KnowledgeIntegration 处理
- ✅ 持久化、可扩展的知识存储池
- ✅ 完善的错误处理和故障恢复
- ✅ CLI 命令便于操作和维护
