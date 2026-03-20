<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-03-20 | Updated: 2026-03-20 -->

# D-Harvest (Knowledge Harvest System)

## Purpose
SharedBrain 的知识收割系统，从外部数据源（网页、API、文件）收集内容，提取结构化知识，验证质量，并存储到知识库中。

## Key Files

| File | Description |
|------|-------------|
| `cli.py` | 命令行工具入口 |
| `README.md` | 系统文档与快速开始指南 |
| `__init__.py` | 包初始化 |

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `sources/` | 数据源连接器（Web、API、文件） |
| `extractors/` | 内容提取器（HTML、JSON、文本） |
| `orchestrator/` | 收割编排器 |
| `quality/` | 质量门控与验证 |
| `storage/` | 知识存储与持久化 |
| `scheduler/` | 定时任务调度 |
| `embeddings/` | 向量嵌入生成 |
| `search/` | 语义搜索 |
| `monitoring/` | 监控指标导出 |
| `deployments/` | 部署配置 |
| `docs/` | 详细文档 |
| `examples/` | 使用示例 |
| `tests/` | 测试套件 |

## For AI Agents

### Working In This Directory
- 系统采用异步架构，使用 `async/await` 模式
- 新增数据源需实现连接器接口
- 质量规则配置在 YAML 文件中
- 所有外部请求使用连接池复用

### Testing Requirements
- 单元测试覆盖核心组件
- 集成测试验证完整收割流程
- 使用模拟数据源进行测试

### Common Patterns
- 连接器使用 `SourceConnector` 基类
- 提取器实现 `ContentExtractor` 接口
- 错误处理使用检查点机制恢复
- 配置通过 YAML 文件管理

## Dependencies

### Internal
- `organs/D-Memory/` - 知识图谱存储
- `nucleus/interfaces/storage.py` - 存储接口

### External
- aiohttp - 异步 HTTP 客户端
- beautifulsoup4 - HTML 解析
- sqlalchemy - 数据库 ORM
- pytest - 测试框架

## System Status
- **Version**: 2.1 (Production Ready)
- **Completion**: 100% P0 Tasks
- **Last Updated**: 2026-03-18

<!-- MANUAL: D-Harvest 相关的手动注释 -->
