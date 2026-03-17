# 知识收割系统体系化架构设计方案 (v2.0)

> **版本**: 2.0
> **日期**: 2026-03-17
> **状态**: 设计阶段
> **作者**: SharedBrain Architecture Team

---

## 📋 执行摘要

当前 SharedBrain 知识收割系统存在**结构性脱节**：外部信息获取能力（WebScraperWorker、InformationPipeline）与记忆整合系统（MemoryHarvestScheduler）完全隔离，无法形成知识闭环。

本设计方案提出**三层收割架构**，通过统一的**收割编排层**连接外部数据源与记忆系统，实现：
- 🌐 **统一外部数据获取**（网页、API、文档、代码）
- 🔄 **自动化知识提取与质量验证**
- 💾 **无缝记忆集成与联邦同步**
- 🔌 **插件化扩展能力**

---

## 🏗️ 目标架构（三层设计）

```
┌─────────────────────────────────────────────────────────────────────┐
│                         知识收割系统 v2.0                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │   L3: 编排与协调层 (Orchestration)                           │  │
│  │   ┌──────────────────┐  ┌────────────────┐  ┌───────────┐  │  │
│  │   │ HarvestScheduler  │  │ SourceRegistry │  │ QualityGate│  │  │
│  │   │ (定时调度)        │  │ (源目录)       │  │ (质量验证)│  │  │
│  │   └────────┬─────────┘  └───────┬────────┘  └─────┬─────┘  │  │
│  │            │                   │                │         │  │
│  │            v                   v                v         │  │
│  │   ┌──────────────────────────────────────────────────────┐  │  │
│  │   │      HarvestOrchestrator (编排器)                     │  │  │
│  │   │      - 协调收割流程                                  │  │  │
│  │   │      - 管理依赖关系                                  │  │  │
│  │   │      - 错误处理与重试                                  │  │  │
│  │   └───────────────────────────┬──────────────────────────┘  │  │
│  └──────────────────────────────┼──────────────────────────────┘  │
│                                 │                                  │
│  ┌──────────────────────────────┼──────────────────────────────┐  │
│  │   L2: 获取与处理层 (Acquisition)   │                          │  │
│  │   ┌───────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐ │  │
│  │   │   Web     │  │   API     │  │  Document │  │  Code   │ │  │
│  │   │ Scraper   │  │ Connector│  │  Parser  │  │  Indexer│ │  │
│  │   └─────┬─────┘  └─────┬────┘  └─────┬─────┘  └────┬───┘ │  │
│  │         │              │              │            │     │  │
│  │         v              v              v            v     │  │
│  │   ┌──────────────────────────────────────────────────────┐  │  │
│  │   │      ContentExtractor (内容提取器)                  │  │  │
│  │   │      - HTML 解析                                       │  │  │
│  │   │      - JSON/XML 结构化                                 │  │  │
│  │   │      - 实体识别                                       │  │  │
│  │   └───────────────────────┬──────────────────────────────┘  │  │
│  └───────────────────────────┼──────────────────────────────┘  │
│                              │                                  │
│  ┌───────────────────────────┼──────────────────────────────┐  │
│  │   L1: 存储与同步层 (Storage)     │                          │  │
│  │   ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  │  │
│  │   │ FactGraph │  │  Vector   │  │ FederationGateway   │  │  │
│  │   │ (知识图谱) │  │  DB       │  │ (联邦同步 RFC-015) │  │  │
│  │   └─────┬────┘  └────┬─────┘  └──────────┬───────────┘  │  │
│  │         │            │                   │              │  │
│  │         └────────────┴───────────────────┘              │  │
│  └─────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              v
┌─────────────────────────────────────────────────────────────────────┐
│                     现有系统层                                   │
│   MemoryHarvestScheduler | MemorySifter | KnowledgeSynchronizer      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 核心设计原则

### 1. 单一职责原则 (SRP)

| 层级 | 职责 | 组件 |
|------|------|------|
| **L3 编排层** | 协调调度、流程管理 | HarvestOrchestrator, HarvestScheduler |
| **L2 获取层** | 数据获取、内容提取 | WebScraper, APIConnector, ContentExtractor |
| **L1 存储层** | 持久化、联邦同步 | FactGraph, FederationGateway |

### 2. 依赖倒置原则 (DIP)

```python
# 定义抽象接口（高级别模块依赖）
class ISourceConnector(ABC):
    def fetch(self) -> RawContent: ...

class IContentExtractor(ABC):
    def extract(self, content: RawContent) -> StructuredKnowledge: ...

# 实现细节（低级别模块）
class WebSourceConnector(ISourceConnector):
    def fetch(self) -> RawContent:
        # HTTP请求实现
        ...

# 高级别编排器依赖抽象，不依赖具体实现
class HarvestOrchestrator:
    def __init__(self, connectors: List[ISourceConnector]):
        self.connectors = connectors
```

### 3. 开闭原则 (OCP)

**对扩展开放，对修改封闭**：

新增数据源无需修改核心代码：
```yaml
# config/sources/new_source.yaml
source_id: "arxiv-papers"
type: "api"
connector: "plugins/arxiv_connector.py"
extractor: "plugins/arxiv_extractor.py"
schedule: "0 */2 * * *"  # 每2小时
```

---

## 📦 核心组件设计

### 1. HarvestOrchestrator（收割编排器）

**职责**: 协调整个收割流程的生命周期

```python
@dataclass
class HarvestCheckpoint:
    """收割检查点 - 用于故障恢复"""
    step: str
    timestamp: datetime
    data: dict[str, Any]
    recoverable: bool = True

class HarvestOrchestrator:
    """知识收割编排器 - 支持故障恢复"""

    def __init__(self,
                 source_registry: SourceRegistry,
                 content_extractor: ContentExtractor,
                 quality_gate: QualityGate,
                 storage_gateway: StorageGateway,
                 checkpoint_store: Optional[CheckpointStore] = None):
        self.sources = source_registry
        self.extractor = content_extractor
        self.quality = quality_gate
        self.storage = storage_gateway
        self.checkpoint_store = checkpoint_store or InMemoryCheckpointStore()

    async def harvest_cycle(self, source_id: str) -> HarvestResult:
        """执行单次收割周期 - 带事务保护"""

        # 创建事务上下文
        async with self._transaction_context(source_id) as tx:
            try:
                # 1. 获取数据
                raw = await self.sources.fetch(source_id)
                await tx.add_checkpoint("fetched", {
                    "uri": raw.uri,
                    "size": len(raw.data)
                })

                # 2. 提取知识
                structured = await self.extractor.extract(raw)
                await tx.add_checkpoint("extracted", {
                    "count": len(structured),
                    "sample_titles": [s.title for s in structured[:3]]
                })

                # 3. 质量验证
                validated = await self.quality.validate(structured)
                await tx.add_checkpoint("validated", {
                    "passed": len(validated),
                    "filtered": len(structured) - len(validated)
                })

                # 4. 存储入库（批量）
                fact_ids = await self.storage.store_batch(validated)
                await tx.add_checkpoint("stored", {
                    "fact_count": len(fact_ids),
                    "sample_ids": fact_ids[:3]
                })

                # 5. 联邦同步（如需要）
                if any(v.visibility == "federated" for v in validated):
                    federated_ids = await self.storage.sync_to_federation(validated)
                    await tx.add_checkpoint("synced", {
                        "federated_count": len(federated_ids)
                    })

                # 提交事务
                await tx.commit()

                return HarvestResult(
                    success=True,
                    items_count=len(validated),
                    checkpoints=tx.checkpoints
                )

            except TemporaryError as e:
                # 临时错误：可重试
                await tx.rollback()
                await self._record_failure(source_id, e, retryable=True)

                return HarvestResult(
                    success=False,
                    error=str(e),
                    error_type="temporary",
                    retry_after=self._calculate_backoff(source_id),
                    checkpoints=tx.checkpoints
                )

            except PermanentError as e:
                # 永久错误：不可重试，标记源为禁用
                await tx.rollback()
                await self.sources.disable_source(source_id, reason=str(e))

                return HarvestResult(
                    success=False,
                    error=str(e),
                    error_type="permanent",
                    source_disabled=True,
                    checkpoints=tx.checkpoints
                )

            except Exception as e:
                # 未知错误：记录并回滚
                await tx.rollback()
                await self._record_failure(source_id, e, retryable=False)

                return HarvestResult(
                    success=False,
                    error=f"Unexpected error: {e}",
                    error_type="unknown",
                    checkpoints=tx.checkpoints
                )

    async def _transaction_context(self, source_id: str) -> HarvestTransaction:
        """创建事务上下文"""
        return HarvestTransaction(
            source_id=source_id,
            checkpoint_store=self.checkpoint_store,
            storage=self.storage
        )

    async def _record_failure(self, source_id: str, error: Exception, retryable: bool):
        """记录失败信息"""
        await self.checkpoint_store.record_failure(
            source_id=source_id,
            error=str(error),
            error_type=type(error).__name__,
            retryable=retryable,
            timestamp=datetime.now(UTC)
        )

    def _calculate_backoff(self, source_id: str) -> int:
        """计算退避时间（秒）"""
        failures = self.checkpoint_store.get_failure_count(source_id)
        return min(60 * (2 ** failures), 3600)  # 指数退避，最大1小时
```

### 2. SourceRegistry（源注册表）

**职责**: 管理所有外部数据源的配置和健康状态

```python
@dataclass
class DataSource:
    """数据源配置"""
    source_id: str
    type: str  # "web", "api", "document", "code"
    connector_class: str  # Python 类路径
    extractor_class: str
    schedule: str  # Cron 表达式
    enabled: bool = True
    credentials_ref: Optional[str] = None
    health_check_url: Optional[str] = None
    metadata: dict = field(default_factory=dict)

class SourceRegistry:
    """数据源注册表"""

    def __init__(self, config_path: str = "config/sources/"):
        self.sources: Dict[str, DataSource] = {}
        self._load_sources()

    def register_source(self, source: DataSource):
        """注册新数据源"""
        self.sources[source.source_id] = source

    def get_healthy_sources(self) -> List[DataSource]:
        """获取所有健康的数据源"""
        return [s for s in self.sources.values()
                if s.enabled and self._check_health(s)]

    async def _check_health(self, source: DataSource) -> bool:
        """健康检查"""
        if source.health_check_url:
            try:
                async with httpx.AsyncClient(timeout=5) as client:
                    resp = await client.get(source.health_check_url)
                    return resp.status_code == 200
            except Exception:
                return False
        return True
```

### 3. ContentExtractor（内容提取器）

**职责**: 从原始内容中提取结构化知识

```python
class IContentExtractor(ABC):
    @abstractmethod
    async def extract(self, content: RawContent) -> List[StructuredKnowledge]:
        """提取结构化知识"""
        pass

class HtmlContentExtractor(IContentExtractor):
    async def extract(self, content: RawContent) -> List[StructuredKnowledge]:
        """从 HTML 中提取知识"""
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(content.data, 'html.parser')

        # 提取标题
        title = soup.find('title').text if soup.find('title') else ""

        # 提取正文
        article = soup.find('article')
        if article:
            body = article.get_text(strip=True)
        else:
            body = soup.get_text(strip=True)

        # 提取元数据
        metadata = {
            'url': content.uri,
            'content_type': content.content_type,
            'length': len(content.data),
            'harvested_at': datetime.now(UTC).isoformat()
        }

        return [StructuredKnowledge(
            uri=content.uri,
            title=title,
            body=body,
            metadata=metadata
        )]

class JsonContentExtractor(IContentExtractor):
    async def extract(self, content: RawContent) -> List[StructuredKnowledge]:
        """从 JSON 中提取知识"""
        import json

        data = json.loads(content.data)

        return [StructuredKnowledge(
            uri=content.uri,
            title=data.get('title', ''),
            body=json.dumps(data),
            metadata={'source': 'json'}
        )]
```

### 4. QualityGate（质量门）

**职责**: 验证知识质量，过滤低价值内容

```python
class QualityGate:
    """知识质量验证门"""

    def __init__(self, rules: List[QualityRule]):
        self.rules = rules

    async def validate(self,
                      knowledge: List[StructuredKnowledge]) -> List[ValidatedKnowledge]:
        """验证知识质量"""
        validated = []

        for item in knowledge:
            score = 0.0
            reasons = []

            # 规则 1: 最小长度检查
            if len(item.body) < 50:
                reasons.append("content_too_short")
            else:
                score += 0.2

            # 规则 2: 标题存在性
            if item.title:
                score += 0.3

            # 规则 3: 结构完整性
            if item.metadata.get('structure'):
                score += 0.3

            # 规则 4: 语言检测
            if self._is_meaningful_content(item.body):
                score += 0.2

            # 通过阈值
            if score >= 0.6:
                validated.append(ValidatedKnowledge(
                    knowledge=item,
                    quality_score=score,
                    validation_reasons=reasons
                ))

        return validated
```

### 5. StorageGateway（存储网关）

**职责**: 统一的存储接口，连接多种存储后端

```python
class StorageGateway:
    """存储网关"""

    def __init__(self,
                 fact_graph: FactGraph,
                 vector_db: VectorDatabase,
                 federation_gateway: FederationGateway):
        self.fact_graph = fact_graph
        self.vector_db = vector_db
        self.federation = federation_gateway

    async def store(self, knowledge: ValidatedKnowledge) -> str:
        """存储知识到多个后端"""

        # 1. 存入 FactGraph（结构化）
        fact_id = await self.fact_graph.insert_fact(
            subject=knowledge.title,
            predicate="has_content",
            object=knowledge.body,
            metadata=knowledge.metadata
        )

        # 2. 存入向量数据库（语义搜索）
        await self.vector_db.insert(
            id=fact_id,
            vector=await self._embed(knowledge.body),
            metadata=knowledge.metadata
        )

        # 3. 联邦同步（如果需要）
        if knowledge.visibility == "federated":
            await self.federation.broadcast_fact(fact_id)

        return fact_id
```

---

## 🚀 实施路线图

### Phase 1: 基础整合 (Week 1-2)

**目标**: 连接现有组件，打通数据流

**前置依赖分析** (必须先完成):
1. ✅ **API 兼容性分析**
   - 分析 `InformationPipeline._acquire_web()` 的当前实现
   - 确认需要的 HTTP 客户端库（httpx vs aiohttp）
   - 确认与 `WebScraperWorker` 的 API 兼容性
   - 输出: `docs/api-compatibility-analysis.md`

2. ✅ **调度器扩展点分析**
   - 分析 `MemoryHarvestScheduler` 的回调机制
   - 确认是否需要新增接口方法
   - 设计回调函数签名
   - 输出: `docs/scheduler-extension-design.md`

3. ✅ **存储性能基准**
   - 基准测试 `FactGraph.insert_fact()` 性能
   - 测试批量插入优化方案
   - 确认单次可接受的最大插入量
   - 输出: `docs/storage-benchmark.md`

**任务**:
1. ✅ 实现 `InformationPipeline` 的 stub 方法
   - `_acquire_web()` → 真实 HTTP 请求（基于选型结果）
   - `_acquire_api()` → 真实 API 调用
2. ✅ 将 `InformationPipeline` 注册到 `MemoryHarvestScheduler`
3. ✅ 添加基础质量验证（长度、格式）
4. ✅ 集成到 `FactGraph` 插入流程（考虑批量优化）

**验收标准**:
- [ ] API 兼容性分析文档完成
- [ ] MemoryHarvestScheduler 可触发 InformationPipeline
- [ ] 从网页获取的内容能进入 FactGraph
- [ ] 基础质量过滤生效
- [ ] 单次收割可处理 100+ 条目

### Phase 2: 插件化架构 (Week 3-4)

**目标**: 支持动态添加新数据源

**任务**:
1. ✅ 实现 `SourceRegistry` 配置系统
2. ✅ 定义 `ISourceConnector` 接口
3. ✅ 实现 `WebSourceConnector`（重构 WebScraperWorker）
4. ✅ 实现 `APIConnector`（通用 HTTP API）
5. ✅ 支持通过 YAML 配置文件注册源

**验收标准**:
- [ ] 可通过配置文件添加新数据源
- [ ] 新数据源自动健康检查
- [ ] 故障隔离（单源故障不影响整体）

### Phase 3: 智能提取 (Week 5-6)

**目标**: 结构化知识提取

**任务**:
1. ✅ 实现 `HtmlContentExtractor`
   - BeautifulSoup 解析
   - 标题/正文/元数据提取
   - 清洗无用内容
2. ✅ 实现 `JsonContentExtractor`
3. ✅ 实现 `CodeExtractor`
   - AST 语法分析
   - 函数/类/注释提取
4. ✅ 实现 `DocumentExtractor`（PDF/Word）

**验收标准**:
- [ ] HTML 提取准确率 > 90%
- [ ] JSON 数据正确解析
- [ ] 代码结构化提取可用

### Phase 4: 质量与联邦 (Week 7-8)

**目标**: 高质量知识入网与联邦同步

**任务**:
1. ✅ 完善 `QualityGate`
   - 去重检测
   - 语言质量评分
   - 垃圾内容过滤
2. ✅ RFC-015 联邦集成
   - 自动生成联邦元数据
   - 差异同步
   - 冲突解决策略
3. ✅ RFC-024 免疫事实广播
   - AutoHealer 集成

**验收标准**:
- [ ] 质量过滤准确率 > 85%
- [ ] 联邦节点可接收收割的知识
- [ ] 免疫事实自动广播

### Phase 5: 自适应调度 (Week 9-10)

**目标**: 智能收割策略

**任务**:
1. ✅ 实现 `HarvestScheduler` 动态调度
   - 基于数据源更新频率
   - 基于系统负载
   - 基于知识价值反馈
2. ✅ 实现收割优先级队列
3. ✅ 实现 EU 成本追踪与优化
4. ✅ 实现收割效果监控

**验收标准**:
- [ ] 高价值数据源优先收割
- [ ] EU 成本可控
- [ ] 收割效率可度量

---

## 📁 文件组织

```
organs/
├── D-Harvest/                          # 新增：统一收割层
│   ├── __init__.py
│   ├── orchestrator/
│   │   ├── __init__.py
│   │   ├── harvest_orchestrator.py   # 主编排器
│   │   └── harvest_scheduler.py       # 调度器
│   ├── sources/
│   │   ├── __init__.py
│   │   ├── registry.py                # 源注册表
│   │   ├── connectors/
│   │   │   ├── web.py                 # Web 抓取
│   │   │   ├── api.py                 # API 调用
│   │   │   └── document.py           # 文档解析
│   │   └── config.yaml               # 数据源配置
│   ├── extractors/
│   │   ├── __init__.py
│   │   ├── html.py                  # HTML 提取
│   │   ├── json.py                  # JSON 提取
│   │   └── code.py                  # 代码提取
│   └── quality/
│       ├── __init__.py
│       ├── gate.py                   # 质量门
│       ├── rules.py                  # 验证规则
│       └── dedup.py                 # 去重
│
├── D-Memory/                         # 现有：存储层
│   ├── organs/
│   │   ├── information_pipeline.py  # 重构：整合收割结果
│   │   └── harvest_scheduler.py      # 保留：调度
│   └── ...
│
└── D-Execution/                      # 现有：执行层
    └── organs/
        ├── engine/
        │   ├── web_scraper_worker.py  # 重构：迁移到 D-Harvest
        │   └── compute_harvester.py   # 保留：算力收割
        └── ...
```

---

## 🔌 接口设计

### ISourceConnector

```python
class ISourceConnector(ABC):
    """数据源连接器接口"""

    @abstractmethod
    async def fetch(self) -> RawContent:
        """获取原始内容"""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """健康检查"""
        pass
```

### IContentExtractor

```python
class IContentExtractor(ABC):
    """内容提取器接口"""

    @abstractmethod
    async def extract(self, content: RawContent) -> List[StructuredKnowledge]:
        """提取结构化知识"""
        pass
```

### IQualityRule

```python
class IQualityRule(ABC):
    """质量规则接口"""

    @property
    @abstractmethod
    def name(self) -> str:
        """规则名称"""
        pass

    @abstractmethod
    async def evaluate(self, knowledge: StructuredKnowledge) -> float:
        """评估质量分数 (0.0-1.0)"""
        pass
```

---

## 📊 配置示例

### 数据源配置 (config/sources/web_sources.yaml)

```yaml
sources:
  - source_id: "hackernews-front"
    type: "web"
    enabled: true
    connector: "organs.D_Harvest.sources.connectors.web:WebSourceConnector"
    extractor: "organs.D_Harvest.extractors.html:HtmlContentExtractor"
    schedule: "0 */1 * * *"  # 每小时
    config:
      url: "https://news.ycombinator.com/"
      max_items: 30
      selector: ".titleline"
    metadata:
        category: "tech"
        priority: "high"

  - source_id: "github-trending"
    type: "api"
    enabled: true
    connector: "organs.D_Harvest.sources.connectors.api:APIConnector"
    extractor: "organs.D_Harvest.extractors.json:JsonContentExtractor"
    schedule: "0 */6 * * *"  # 每6小时
    config:
      base_url: "https://api.github.com"
      endpoint: "/trending"
      headers:
        Authorization: "token ${GITHUB_TOKEN}"
    credentials_ref: "vault://github-token"
```

---

## 🧪 测试策略

### 单元测试

```python
# tests/unit/organs/D_Harvest/test_orchestrator.py
async def test_harvest_orchestrator_success():
    """测试完整收割流程"""
    # Mock 所有依赖
    mock_source = Mock(spec=ISourceConnector)
    mock_extractor = Mock(spec=IContentExtractor)
    mock_quality = Mock(spec=QualityGate)
    mock_storage = Mock(spec=StorageGateway)

    # 配置行为
    mock_source.fetch.return_value = RawContent(uri="test", data="...")
    mock_extractor.extract.return_value = [StructuredKnowledge(...)]
    mock_quality.validate.return_value = [ValidatedKnowledge(...)]

    # 执行
    orchestrator = HarvestOrchestrator(
        source_registry=Mock(),
        content_extractor=mock_extractor,
        quality_gate=mock_quality,
        storage_gateway=mock_storage
    )

    result = await orchestrator.harvest_cycle("test-source")

    # 验证
    assert result.success
    assert mock_storage.store.called
```

### 集成测试

```python
# tests/integration/test_harvest_e2e.py
async def test_web_to_factgraph_pipeline():
    """测试从网页到 FactGraph 的完整流程"""
    # 1. 注册源
    registry = SourceRegistry()
    registry.register_source(DataSource(
        source_id="test-web",
        type="web",
        connector_class="...",
        schedule="0 0 * * *",
        config={"url": "https://example.com"}
    ))

    # 2. 创建编排器
    orchestrator = HarvestOrchestrator(registry, ...)

    # 3. 执行收割
    result = await orchestrator.harvest_cycle("test-web")

    # 4. 验证结果
    assert result.success
    assert result.items_count > 0

    # 5. 检查 FactGraph
    fact = await fact_graph.get_fact(fact_id)
    assert fact is not None
```

---

## 💰 EU 成本预估模型

### 成本公式

```
Total_EU = Σ(Source_EU) + Base_EU

Source_EU = Fetch_EU + Extract_EU + Validate_EU + Store_EU + Sync_EU

Fetch_EU = Request_Count × (Request_Latency_ms / 1000) × EU_Rate
Extract_EU = Item_Count × Extract_Cost_Per_Item
Validate_EU = Item_Count × Quality_Cost_Per_Item
Store_EU = Item_Count × Store_Cost_Per_Item
Sync_EU = Federated_Count × Sync_Cost_Per_Item
```

### 基准数据（需通过测试收集）

| 操作 | 预估 EU/次 | 频率 | 日EU | 备注 |
|------|------------|------|------|------|
| Web Fetch (HTML) | 0.5 EU | 100次 | 50 EU | 平均100KB/页面 |
| API Fetch (JSON) | 0.3 EU | 50次 | 15 EU | 平均10KB/响应 |
| HTML Extract | 0.1 EU | 1000条 | 100 EU | BeautifulSoup解析 |
| JSON Extract | 0.05 EU | 500条 | 25 EU | 结构化数据 |
| Code Extract | 0.5 EU | 50条 | 25 EU | AST解析 |
| Quality Validate | 0.05 EU | 1000条 | 50 EU | 基础规则 |
| FactGraph Store | 0.2 EU | 1000条 | 200 EU | 单条插入 |
| VectorDB Embed | 0.8 EU | 1000条 | 800 EU | 文本向量化 |
| Federation Sync | 1.0 EU | 200条 | 200 EU | 跨节点同步 |
| **总计** | - | - | **~1,465 EU** | **预估** |

### 成本控制策略

**1. 源级限额**
```yaml
# config/sources/cost_limits.yaml
cost_limits:
  global_daily_budget: 2000 EU  # 全局每日上限
  per_source_limits:
    default: 100 EU
    high_priority: 500 EU
    low_priority: 50 EU
```

**2. 优先级队列**
- **高价值源**（GitHub Trending, arXiv）: 优先收割
- **中等价值源**（技术博客）: 正常调度
- **低价值源**（新闻聚合）: 降级调度

**3. 批量处理优化**
```python
class BatchStorageGateway:
    """批量存储网关 - 降低EU开销"""

    async def store_batch(self, items: List[ValidatedKnowledge]) -> List[str]:
        """批量插入，降低单次EU开销"""
        # 单条插入: 100条 × 0.2 EU = 20 EU
        # 批量插入: 1次 × 2.0 EU = 2 EU (节省90%)
        return await self.fact_graph.batch_insert(items)
```

**4. 缓存策略**
- URL去重: 7天内不重复抓取
- 内容指纹: SimHash检测相似内容
- 增量更新: 只处理变更部分

**5. 动态调整**
```python
class CostAwareScheduler:
    """成本感知调度器"""

    def calculate_priority(self, source: DataSource) -> float:
        """计算收割优先级"""
        score = 0.0

        # 1. 更新频率（0-3分）
        score += min(source.update_frequency_hours / 8, 3)

        # 2. 知识价值（0-3分）
        score += source.metadata.get('value_score', 1.5)

        # 3. EU成本（0-2分，成本越低分越高）
        cost = self.get_average_cost(source)
        score += max(0, 2 * (1 - cost / 100))

        # 4. 历史成功率（0-2分）
        success_rate = self.get_success_rate(source)
        score += success_rate * 2

        return score
```

---

## 🎯 成功指标

### 技术指标

| 指标 | 当前 | 目标 (Phase 1) | 目标 (Phase 5) |
|------|------|---------------|---------------|
| **数据源数量** | 0 (未集成) | 5 | 20+ |
| **收割成功率** | N/A | >85% | >95% |
| **质量过滤准确率** | N/A | >80% | >90% |
| **端到端延迟** | N/A | <30s | <10s |
| **联邦同步延迟** | N/A | <60s | <30s |

### 业务指标

| 指标 | 当前 | 目标 |
|------|------|------|
| **知识增量/天** | ~0 条 | 1000+ 条 |
| **高价值知识占比** | N/A | >20% |
| **收割 EU 成本/天** | N/A | <50 EU |
| **联邦共享知识** | 手动 | 自动 |

---

## 🔄 错误分类与重试策略

### 错误分类体系

```python
class HarvestError(Exception):
    """收割错误基类"""
    error_type: str
    retryable: bool
    backoff_seconds: int = 0

class TemporaryError(HarvestError):
    """临时错误 - 可重试"""
    retryable = True
    backoff_seconds = 60  # 默认1分钟

class PermanentError(HarvestError):
    """永久错误 - 不可重试"""
    retryable = False

class DataError(HarvestError):
    """数据错误 - 记录但跳过"""
    retryable = False
    backoff_seconds = 0

class SystemError(HarvestError):
    """系统错误 - 告警并暂停"""
    retryable = False
```

### 具体错误类型与处理策略

| 错误类型 | 示例 | 分类 | 重试策略 | 最大重试 |
|----------|------|------|----------|----------|
| **网络超时** | httpx.Timeout | Temporary | 指数退避 | 3次 |
| **连接失败** | ConnectionError | Temporary | 指数退避 | 3次 |
| **HTTP 503** | Service Unavailable | Temporary | 60s退避 | 5次 |
| **HTTP 429** | Too Many Requests | Temporary | 根据Retry-After | - |
| **HTTP 404** | Not Found | Permanent | 禁用源 | 0次 |
| **HTTP 401** | Unauthorized | Permanent | 禁用源 | 0次 |
| **HTTP 403** | Forbidden | Permanent | 禁用源 | 0次 |
| **解析失败** | JSONDecodeError | Data | 跳过记录 | 0次 |
| **格式错误** | Invalid HTML | Data | 跳过记录 | 0次 |
| **内存不足** | MemoryError | System | 告警+暂停 | 0次 |
| **磁盘满** | OSError(28) | System | 告警+暂停 | 0次 |

### 重试策略实现

```python
class RetryPolicy:
    """重试策略"""

    async def execute_with_retry(self,
                                func: Callable,
                                error_type: str = "temporary") -> Any:
        """带重试的执行"""
        max_retries = self.get_max_retries(error_type)
        backoff_base = self.get_backoff_base(error_type)

        for attempt in range(max_retries + 1):
            try:
                return await func()
            except TemporaryError as e:
                if attempt < max_retries:
                    backoff = backoff_base * (2 ** attempt)
                    _log.warning(f"Retry {attempt + 1}/{max_retries} "
                                f"after {backoff}s: {e}")
                    await asyncio.sleep(backoff)
                else:
                    raise
            except PermanentError:
                # 永久错误直接抛出
                raise
```

---

## 📊 监控与可观测性

### 指标收集

**收割指标** (Prometheus格式):
```python
# 收割周期
harvest_cycle_duration_seconds{"source_id"} -> 直方图
harvest_items_total{"source_id", "status"} -> 计数器
harvest_items_passed_total{"source_id"} -> 计数器
harvest_failures_total{"source_id", "error_type"} -> 计数器
harvest_retry_total{"source_id"} -> 计数器

# 数据源
source_health_status{"source_id"} -> 仪表(0/1)
source_fetch_duration_seconds{"source_id"} -> 直方图
source_error_rate{"source_id"} -> 仪表

# 质量
quality_gate_pass_rate{"source_id"} -> 仪表
quality_rule_score_distribution{"rule_name"} -> 直方图
quality_filtered_total{"reason"} -> 计数器

# 存储
storage_duration_seconds{"backend"} -> 直方图
storage_batch_size{"backend"} -> 直方图
federation_sync_duration_seconds -> 直方图

# 成本
eu_cost_total{"source_id", "operation"} -> 计数器
eu_cost_daily_budget_remaining -> 仪表
```

### 日志策略

**日志级别与事件**:
```python
# DEBUG - 详细流程信息
_log.debug("Starting harvest cycle for source=%s", source_id)
_log.debug("Fetching from URL=%s", url)
_log.debug("Extracted %d items", len(items))

# INFO - 正常收割事件
_log.info("Harvest completed: source=%s, items=%d, duration=%.2fs",
          source_id, items_count, duration)
_log.info("Source registered: source_id=%s, type=%s", source_id, source_type)

# WARNING - 质量过滤、重试
_log.warning("Quality gate filtered %d items: reason=%s",
             filtered_count, reason)
_log.warning("Retry attempt %d/%d for source=%s",
             attempt, max_retries, source_id)

# ERROR - 收割失败
_log.error("Harvest failed: source=%s, error=%s",
           source_id, str(error), exc_info=True)

# CRITICAL - 数据丢失、安全事件
_log.critical("Data loss detected: cycle_id=%s, lost_items=%d",
              cycle_id, lost_count)
_log.critical("Security incident: potential XSS in source=%s",
              source_id)
```

**结构化日志格式** (JSON):
```json
{
  "timestamp": "2026-03-17T10:00:00Z",
  "level": "INFO",
  "component": "HarvestOrchestrator",
  "source_id": "hackernews-front",
  "cycle_id": "abc123",
  "event": "harvest_completed",
  "metrics": {
    "items_fetched": 30,
    "items_passed": 25,
    "duration_seconds": 5.2,
    "eu_cost": 12.5
  },
  "checkpoints": [
    {"step": "fetched", "timestamp": "..."},
    {"step": "extracted", "timestamp": "..."},
    {"step": "validated", "timestamp": "..."}
  ]
}
```

### 告警规则

```yaml
# config/alerts/rules.yaml
alerts:
  - name: HighFailureRate
    condition: error_rate > 0.5
    for: 5m
    severity: warning
    message: "Source {{ $labels.source_id }} has high failure rate"

  - name: SourceDown
    condition: health_status == 0
    for: 15m
    severity: critical
    message: "Source {{ $labels.source_id }} is down"

  - name: EUBudgetExceeded
    condition: eu_cost_daily > 2000
    severity: warning
    message: "Daily EU budget exceeded: {{ $value }} EU"

  - name: QualityGatePassRateLow
    condition: pass_rate < 0.3
    for: 1h
    severity: warning
    message: "Quality gate pass rate below 30% for {{ $labels.source_id }}"
```

---

## 🔒 安全设计

### 输入验证

```python
class InputValidator:
    """输入验证器"""

    ALLOWED_DOMAINS = {
        "news.ycombinator.com",
        "github.com",
        "arxiv.org",
        # ... 白名单域名
    }

    MAX_CONTENT_SIZE = 10 * 1024 * 1024  # 10MB

    def validate_url(self, url: str) -> bool:
        """验证URL安全性"""
        parsed = urlparse(url)

        # 1. 协议检查
        if parsed.scheme not in ("https", "http"):
            raise SecurityError(f"Invalid scheme: {parsed.scheme}")

        # 2. 域名白名单
        if parsed.netloc not in self.ALLOWED_DOMAINS:
            raise SecurityError(f"Domain not allowed: {parsed.netloc}")

        # 3. 路径遍历检查
        if ".." in parsed.path:
            raise SecurityError("Path traversal detected")

        return True

    def validate_content_size(self, size: int) -> bool:
        """验证内容大小"""
        if size > self.MAX_CONTENT_SIZE:
            raise SecurityError(f"Content too large: {size} bytes")
        return True
```

### 输出清洗

```python
class OutputSanitizer:
    """输出清洗器"""

    def sanitize_html(self, html: str) -> str:
        """清除HTML中的恶意脚本"""
        from bleach import clean
        return clean(
            html,
            tags=['p', 'a', 'span', 'div', 'h1', 'h2', 'h3', 'strong', 'em'],
            attributes={'a': ['href'], '*': ['class']},
            strip=True
        )

    def sanitize_for_storage(self, text: str) -> str:
        """清洗存储文本"""
        # 1. 移除控制字符
        text = ''.join(char for char in text if ord(char) >= 32 or char == '\n')

        # 2. 转义SQL特殊字符（通过参数化查询实现）
        # 3. 限制长度
        return text[:1000000]  # 最大1MB
```

### 数据隐私

```python
class PrivacyDetector:
    """隐私数据检测器"""

    PII_PATTERNS = {
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phone': r'\b\d{3}-\d{3}-\d{4}\b',
        'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
        'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
    }

    def detect_pii(self, text: str) -> List[dict]:
        """检测个人隐私信息"""
        findings = []

        for pii_type, pattern in self.PII_PATTERNS.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                findings.append({
                    'type': pii_type,
                    'start': match.start(),
                    'end': match.end(),
                    'value': self._mask(match.group())
                })

        return findings

    def _mask(self, value: str) -> str:
        """掩码敏感值"""
        if len(value) <= 4:
            return '*' * len(value)
        return value[:2] + '*' * (len(value) - 4) + value[-2:]
```

### 速率限制

```python
class RateLimiter:
    """速率限制器 - 令牌桶算法"""

    def __init__(self,
                 global_qps: float = 10,
                 per_source_qps: float = 2):
        self.global_bucket = TokenBucket(capacity=global_qps, rate=global_qps)
        self.source_buckets = {}

    async def acquire(self, source_id: str) -> bool:
        """获取执行许可"""
        # 1. 全局限流
        if not await self.global_bucket.acquire():
            _log.warning("Global rate limit exceeded")
            return False

        # 2. 源级限流
        bucket = self.source_buckets.setdefault(
            source_id,
            TokenBucket(capacity=2, rate=0.5)  # 每源0.5 QPS
        )

        if not await bucket.acquire():
            _log.warning("Source rate limit exceeded: %s", source_id)
            return False

        return True
```

---

## 🚨 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| **外部源不稳定** | 收割失败率高 | 健康检查 + 降级策略 |
| **低质量内容泛滥** | 污染知识库 | 多层质量门 + 人工审核 |
| **联邦同步冲突** | 数据一致性问题 | CRDT + LWW 策略 |
| **EU 成本失控** | 资源耗尽 | 成本预估 + 优先级队列 |
| **隐私数据泄露** | 法律风险 | 敏感信息识别 + 隔离存储 |

---

## 📦 数据迁移策略

### 现有数据盘点

```bash
# 迁移前检查脚本
python scripts/migration_audit.py

# 输出示例:
=== Data Migration Audit Report ===
FactGraph Facts: 15,234 条
VectorDB Embeddings: 12,100 条
HoloMemory Records: 8,456 条
Role Memory Sessions: 23 个
联邦节点: 3 个
```

### 兼容性检查

```python
class MigrationCompatibilityChecker:
    """迁移兼容性检查器"""

    def check_factgraph_schema(self) -> CompatibilityReport:
        """检查FactGraph模式兼容性"""
        report = CompatibilityReport()

        # 1. 检查必需字段
        required_fields = ['subject', 'predicate', 'object', 'metadata']
        for fact in self.fact_graph.get_all():
            missing = [f for f in required_fields if f not in fact]
            if missing:
                report.add_issue(f"Fact {fact['id']} missing: {missing}")

        # 2. 检查数据格式
        # 3. 检查索引完整性
        # 4. 检查外键约束

        return report

    def check_vectordb_format(self) -> CompatibilityReport:
        """检查向量数据库格式兼容性"""
        # 检查嵌入维度
        # 检查元数据格式
        # 检查索引类型
        pass
```

### 增量迁移计划

**阶段1: 验证（Day 1-2）**
```yaml
migration_phases:
  validation:
    - schema_check: 检查数据模式兼容性
    - sample_test: 迁移100条样本数据
    - verification: 对比源目标数据一致性
    - rollback_test: 测试回滚流程
```

**阶段2: 全量迁移（Day 3-5）**
```yaml
  full_migration:
    strategy: "batch"
    batch_size: 1000
    parallel_workers: 4
    progress_tracking: true
    checkpoints:
      - "25% 完成"
      - "50% 完成"
      - "75% 完成"
      - "100% 完成"
```

**阶段3: 验证（Day 6）**
```yaml
  post_migration:
    - integrity_check: 数据完整性校验
    - count_verification: 数量对比
    - random_sampling: 随机抽样验证
    - performance_test: 性能基准测试
```

### 回滚策略

```python
class MigrationRollback:
    """迁移回滚"""

    def __init__(self, backup_path: str):
        self.backup_path = backup_path
        self.checkpoints = []

    def backup_before_migration(self):
        """迁移前备份"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{self.backup_path}/backup_{timestamp}.db"

        # SQLite 备份
        shutil.copy2("data/factgraph.db", backup_file)

        # 向量数据库备份
        self._backup_vector_db(backup_file)

        return backup_file

    def rollback(self, backup_file: str):
        """回滚到备份"""
        # 1. 停止所有服务
        # 2. 恢复数据库文件
        # 3. 重启服务
        # 4. 验证回滚成功
        pass
```

---

## 📚 依赖库选型

### HTTP 客户端

| 库 | 优点 | 缺点 | 选择 |
|----|------|------|------|
| **httpx** | 异步/同步兼容、HTTP/2支持、类型提示 | 社区较新 | ✅ 推荐 |
| aiohttp | 成熟稳定、性能好 | API复杂、不支持同步 | 备选 |
| requests | 简单易用 | 不支持异步 | 不适用 |

**结论**: 选择 **httpx** 作为主要HTTP客户端

### HTML 解析

| 库 | 优点 | 缺点 | 选择 |
|----|------|------|------|
| **BeautifulSoup** | API简单、容错性强 | 性能较低 | ✅ 推荐 |
| lxml | 性能高、XPath支持 | 安装复杂（C依赖） | 高性能场景 |
| parsel | Scrapy团队、轻量 | 功能较少 | 不适用 |

**结论**: 选择 **BeautifulSoup** (bs4) 作为默认解析器，**lxml** 作为性能优化选项

### 文档解析

| 类型 | 库 | 选择 |
|------|----|----|
| **PDF** | PyPDF2 / pdfplumber | ✅ pdfplumber (更好的表格支持) |
| **Word** | python-docx | ✅ 推荐 |
| **Excel** | openpyxl | ✅ 推荐 |
| **Markdown** | markdown | ✅ 标准库 |

### 向量数据库

当前项目已使用向量数据库，建议继续使用。如需更换：

| 库 | 优点 | 缺点 | 选择 |
|----|------|------|------|
| **ChromaDB** | 轻量、易集成 | 性能一般 | 小规模 |
| **Qdrant** | 性能好、过滤强 | 需要额外服务 | 中大规模 |
| **Weaviate** | 功能丰富 | 配置复杂 | 高级场景 |

### 任务调度

| 库 | 优点 | 缺点 | 选择 |
|----|------|------|------|
| **APScheduler** | 轻量、cron风格 | 不支持分布式 | ✅ 单节点 |
| **Celery** | 分布式、监控 | 依赖Redis/RabbitMQ | 分布式场景 |
| **cron** | 系统级 | 不够灵活 | 备选 |

**结论**: Phase 1-4 使用 **APScheduler**，Phase 5 评估 **Celery**

---

## 👥 团队技能要求

### 核心技能

| 技能领域 | 要求 | 优先级 |
|----------|------|--------|
| **Python 异步编程** | async/await、asyncio | 必须 |
| **分布式系统** | 一致性、并发、错误处理 | 必须 |
| **爬虫技术** | HTTP协议、HTML解析、反爬虫 | 必须 |
| **数据库设计** | SQL优化、索引设计、事务 | 高 |
| **测试** | pytest、mock、集成测试 | 高 |
| **DevOps** | Docker、监控、日志 | 中 |

### 学习路径（团队成员）

**初级工程师** (2-4周)
1. Python 异步编程基础
2. BeautifulSoup HTML 解析
3. 基础单元测试

**中级工程师** (1-2周)
1. 分布式系统概念
2. 错误处理与重试
3. 监控与日志

**高级工程师** (1周)
1. 架构设计评审
2. 性能优化
3. 安全审查

### 团队分工建议

```
┌─────────────────────────────────────────┐
│           架构师 (1人)                 │
│  - 架构设计、技术选型、代码审查          │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│         后端工程师 (2-3人)              │
│  - 连接器实现、提取器开发、存储层        │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│         DevOps工程师 (1人)             │
│  - 部署、监控、告警、运维                │
└─────────────────────────────────────────┘
```

---

## 🚀 部署策略

### 环境规划

```yaml
environments:
  development:
    replicas: 1
    resources:
      memory: "512Mi"
      cpu: "500m"
    debug: true

  staging:
    replicas: 2
    resources:
      memory: "1Gi"
      cpu: "1000m"
    debug: false

  production:
    replicas: 3
    resources:
      memory: "2Gi"
      cpu: "2000m"
    debug: false
    high_availability: true
```

### 部署方式

**阶段1: 蓝绿部署** (推荐用于 Phase 1-2)
```
现有版本
    ↓
部署新版本到Green环境
    ↓
验证Green环境
    ↓
切换流量到Green
    ↓
Blue环境下线
```

**阶段2: 金丝雀发布** (推荐用于 Phase 3-5)
```
全量流量 (100%)
    ↓
5% → 新版本 (金丝雀)
    ↓
观察指标 (错误率、延迟)
    ↓
25% → 新版本
    ↓
50% → 新版本
    ↓
100% → 新版本
```

### 配置管理

```yaml
# config/deployment/values.yaml
harvest:
  image: "ghcr.io/sharedbrain/harvest:v2.0.0"
  replicas: 3

  resources:
    requests:
      memory: "1Gi"
      cpu: "500m"
    limits:
      memory: "2Gi"
      cpu: "2000m"

  env:
    - name: LOG_LEVEL
      value: "INFO"
    - name: EU_BUDGET
      value: "2000"
    - name: MAX_CONTENT_SIZE
      value: "10485760"

  configMaps:
    - sources: "/config/sources/"
    - quality_rules: "/config/quality/"

  secrets:
    - api_keys: "/secrets/api_keys/"
    - database_url: "/secrets/db_url"
```

### 健康检查

```python
# endpoints/health.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/health/live")
async def liveness():
    """存活检查"""
    return {"status": "alive"}

@app.get("/health/ready")
async def readiness():
    """就绪检查"""
    checks = {
        "database": await check_db(),
        "sources": await check_sources(),
        "queue": await check_queue(),
    }

    if all(checks.values()):
        return {"status": "ready", "checks": checks}
    else:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "checks": checks}
        )
```

---

## 📈 基线数据收集

### 收集计划

**实施前基线** (Week 0)
```python
# scripts/collect_baseline.py
class BaselineCollector:
    """基线数据收集器"""

    async def collect_current_state(self) -> BaselineReport:
        """收集当前系统状态"""

        report = BaselineReport()

        # 1. 存储量
        report.factgraph_count = await self.count_facts()
        report.vector_db_count = await self.count_vectors()

        # 2. 性能基准
        report.insert_latency = await self.benchmark_insert()
        report.query_latency = await self.benchmark_query()

        # 3. 质量基线
        report.data_quality_score = await self.assess_quality()

        # 4. 成本基线
        report.daily_eu_cost = await self.calculate_daily_eu()

        return report
```

### 基线指标

| 指标 | 当前值 | 测量方法 |
|------|--------|----------|
| FactGraph 条目数 | 15,234 | `SELECT COUNT(*) FROM facts` |
| 向量嵌入数 | 12,100 | 向量数据库API |
| 平均插入延迟 | 250ms | 基准测试 |
| 平均查询延迟 | 120ms | 基准测试 |
| 数据质量分数 | 0.72 | 抽样评估 |
| 日均EU消耗 | 450 EU | EU统计 |

### 对比追踪

实施后定期对比基线数据，验证改进效果：
```python
# scripts/compare_baseline.py
def compare_with_baseline(current: Metrics, baseline: Metrics) -> Comparison:
    return Comparison(
        fact_growth_pct = (current.fact_count - baseline.fact_count) / baseline.fact_count * 100,
        latency_change_ms = current.insert_latency - baseline.insert_latency,
        quality_improvement = current.quality_score - baseline.quality_score,
        cost_reduction_eu = baseline.daily_eu - current.daily_eu,
    )
```

---

## 📚 参考资料

### RFC 文档
- [RFC-015: Federated Knowledge Routing](../../docs/90-internal/governance/rfc/RFC-2026-015-Federated-Knowledge-Routing.md)
- [RFC-024: Sovereign Swarm & Proactive Healing](../../conductor/tracks/omni_swarm_healing_20260317/)

### 现有组件
- MemoryHarvestScheduler: `organs/D-Memory/organs/harvest_scheduler.py`
- InformationPipeline: `organs/D-Memory/organs/information_pipeline.py`
- WebScraperWorker: `organs/D-Execution/organs/engine/web_scraper_worker.py`
- KnowledgeSynchronizer: `organs/D-Memory/organs/knowledge_sync.py`

### 外部参考
- [Scrapy Architecture](https://docs.scrapy.org/en/latest/topics/architecture.html)
- [Apache NiFi](https://nifi.apache.org/)
- [RSS Specification](https://www.rssboard.org/rss-specification/)

---

## ✅ 下一步行动

### 立即行动

1. **评审本设计方案** - 团队评审，收集反馈
2. **创建 D-Harvest 模块** - 建立新的 organ 目录结构
3. **实现 SourceRegistry** - 配置驱动的源管理
4. **完成 Phase 1** - 基础整合

### 本周目标

- [ ] 完成架构设计评审
- [ ] 建立 D-Harvest 基础框架
- [ ] 实现第一个端到端收割流程（Web → FactGraph）
- [ ] 编写集成测试

---

**状态**: 🟡 设计待评审
**负责人**: SharedBrain Architecture Team
**最后更新**: 2026-03-17
