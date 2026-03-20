# D-Harvest Knowledge Harvesting Quick Start

# D-Harvest 知识收割快速开始指南

**5分钟上手 SharedBrain 知识收割系统**

> **Looking for the system-level quick start?**
> This guide covers the **D-Harvest** organ (knowledge harvesting) only.
> For the full SharedBrain B-OS quick start, see [`docs/00-overview/02-quick-start.md`](docs/00-overview/02-quick-start.md).

---

## 🚀 快速安装

### 前置要求

- Python 3.13+
- pip 或 poetry
- Git

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/your-org/SharedBrain.git
cd SharedBrain

# 2. 安装依赖
pip install -r requirements.txt

# 3. 验证安装
python -c "from organs.D-Harvest.orchestrator import HarvestOrchestrator; print('✓ D-Harvest 安装成功')"
```

---

## ⚡ 5分钟快速示例

### 示例 1: 抓取单个网页

```python
import asyncio
from organs.D-Harvest.sources.connectors import WebSourceConnector, WebSourceConfig
from organs.D-Harvest.extractors.html import HtmlContentExtractor
from organs.D-Harvest.storage.knowledge_store import KnowledgeStore

async def harvest_webpage():
    # 配置数据源
    config = WebSourceConfig(
        url="https://example.com/article",
        timeout=10.0
    )

    # 创建组件
    connector = WebSourceConnector(config)
    extractor = HtmlContentExtractor()
    store = KnowledgeStore("knowledge.db")

    # 获取内容
    content = await connector.fetch()
    print(f"获取到 {len(content.data)} 字节")

    # 提取知识
    knowledge = await extractor.extract(content)
    print(f"提取到 {len(knowledge.facts)} 个事实")

    # 存储知识
    await store.store(knowledge)
    print("✓ 知识已存储")

# 运行
asyncio.run(harvest_webpage())
```

### 示例 2: 抓取 API 数据

```python
from organs.D-Harvest.sources.connectors import ApiSourceConnector, ApiSourceConfig

async def harvest_api():
    # 配置 API 数据源
    config = ApiSourceConfig(
        url="https://api.github.com/repos/python/cpython/issues",
        method="GET",
        auth_type="none",  # 或 "bearer", "api_key", "basic"
        pagination_type="link",  # Link header 分页
        max_pages=3
    )

    # 创建连接器
    connector = ApiSourceConnector(config)

    # 健康检查
    is_healthy = await connector.health_check()
    print(f"API 状态: {'✓ 健康' if is_healthy else '✗ 不可用'}")

    # 获取数据
    content = await connector.fetch()
    print(f"获取到 {len(content.data)} 字节")

# 运行
asyncio.run(harvest_api())
```

### 示例 3: 使用编排器

```python
from organs.D-Harvest.orchestrator import HarvestOrchestrator
from organs.D-Harvest.sources.registry import SourceRegistry
from organs.D-Harvest.extractors.html import HtmlContentExtractor
from organs.D-Harvest.quality.gate import QualityGate
from organs.D-Harvest.storage.knowledge_store import KnowledgeStore

async def harvest_with_orchestrator():
    # 注册数据源
    registry = SourceRegistry()
    registry.register("web", "https://example.com", type="web")

    # 创建组件
    extractor = HtmlContentExtractor()
    quality_gate = QualityGate()
    store = KnowledgeStore("knowledge.db")

    # 创建编排器
    orchestrator = HarvestOrchestrator(
        source_registry=registry,
        content_extractor=extractor,
        quality_gate=quality_gate,
        knowledge_store=store
    )

    # 执行收割
    result = await orchestrator.harvest("web")

    if result.success:
        print(f"✓ 成功收割 {result.items_count} 个条目")
    else:
        print(f"✗ 失败: {result.error}")

# 运行
asyncio.run(harvest_with_orchestrator())
```

---

## 🛠️ CLI 工具

D-Harvest 提供了便捷的命令行工具：

### 验证配置

```bash
# 验证数据源配置
python -m organs.D_Harvest.cli validate --source config/sources.yaml

# 验证质量门控配置
python -m organs.D_Harvest.cli validate --quality config/quality.yaml
```

### 测试数据源

```bash
# 测试单个数据源
python -m organs.D_Harvest.cli test --source web --url https://example.com

# 测试所有已注册的数据源
python -m organs.D_Harvest.cli test --all
```

### 查看状态

```bash
# 查看系统状态
python -m organs.D_Harvest.cli status

# 查看数据源统计
python -m organs.D_Harvest.cli status --sources

# 查看存储统计
python -m organs.D_Harvest.cli status --storage
```

---

## 📁 配置文件

### 数据源配置 (sources.yaml)

```yaml
sources:
  - name: tech-blog
    type: web
    url: https://blog.example.com
    schedule: "0 */6 * * *"  # 每6小时
    enabled: true

  - name: api-issues
    type: api
    url: https://api.github.com/repos/example/repo/issues
    auth_type: bearer
    auth_token: ${GITHUB_TOKEN}
    pagination_type: link
    max_pages: 5
    enabled: true
```

### 质量门控配置 (quality.yaml)

```yaml
rules:
  - name: min-content-length
    type: content_size
    params:
      min_length: 100
    action: reject

  - name: detect-spam
    type: keyword_detection
    params:
      keywords: ["spam", "advertisement"]
    action: reject

  - name: language-detection
    type: language
    params:
      allowed_languages: ["en", "zh"]
    action: accept
```

---

## 🐳 Docker 快速启动

### 本地开发

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f sharedbrain

# 访问服务
# Health: http://localhost:8080/health
# API:    http://localhost:7420
# Prometheus: http://localhost:9090
# Grafana:    http://localhost:3000
```

### 生产部署（Kubernetes）

```bash
# 部署到 Kubernetes
kubectl apply -f organs/D_Harvest/deployments/kubernetes/

# 检查状态
kubectl get pods -n sharedbrain
kubectl get svc -n sharedbrain

# 查看日志
kubectl logs -f -n sharedbrain -l app=sharedbrain
```

---

## 🔧 故障排查

### 问题 1: 导入错误

```bash
# 错误: ModuleNotFoundError: No module named 'organs.D_Harvest'

# 解决方案: 确保在项目根目录运行
cd /path/to/SharedBrain
export PYTHONPATH="/path/to/SharedBrain:$PYTHONPATH"
```

### 问题 2: 数据源连接超时

```python
# 增加超时时间
config = WebSourceConfig(
    url="https://example.com",
    timeout=30.0,  # 30秒超时
    max_retries=5  # 最多重试5次
)
```

### 问题 3: 质量门控拒绝所有内容

```python
# 调整质量门控阈值
quality_gate = QualityGate(
    min_confidence=0.3,  # 降低置信度阈值
    min_content_length=50  # 降低最小内容长度
)
```

---

## 📚 下一步

- 📖 [完整文档](organs/D_Harvest/README.md)
- 🎯 [配置指南](docs/configuration-guide.md)
- 📊 [监控指南](organs/D_Harvest/docs/monitoring-guide.md)
- 🧪 [测试指南](tests/README.md)

---

## 💡 最佳实践

1. **开始小规模**: 先从单个数据源开始测试
2. **使用健康检查**: 定期检查数据源可用性
3. **配置重试**: 设置合理的重试次数和延迟
4. **监控质量**: 使用质量门控过滤低质量内容
5. **定期备份**: 定期备份知识库数据库

---

**快速开始完成后，您将能够：**
- ✅ 从网页和API获取内容
- ✅ 提取结构化知识
- ✅ 存储和管理知识库
- ✅ 监控系统健康状况

**需要帮助？** 查看 [完整文档](organs/D_Harvest/README.md) 或 [提交问题](https://github.com/your-org/SharedBrain/issues)
