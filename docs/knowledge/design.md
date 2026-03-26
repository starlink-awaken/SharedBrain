# SharedBrain 知识管理系统 (Knowledge Domain)

> **D-KnowledgeIntegration 子系统增强方案** - AI领域知识收集、整合与应用

## 概述

本文档描述了一个面向个人/小型团队的 AI 知识管理系统，作为 SharedBrain B-OS 的 **D-KnowledgeIntegration** 域的增强模块。

### 与 B-OS 的关系

```
SharedBrain B-OS 架构
├── Nucleus (微内核)
├── D-Domains (功能器官)
│   ├── D-Execution      # 执行域
│   ├── D-Memory         # 记忆域
│   ├── D-KnowledgeIntegration  # ← 知识整合域
│   │   ├── 现有: FactGraph, TripleStore
│   │   └── 新增: Knowledge Manager (本文档)
│   ├── D-Gateway        # 网关域
│   └── ...其他域
└── Synapse (联邦突触)
```

### 核心价值

- **知识获取** - 自动抓取知乎、微信、GitHub等AI内容
- **知识整合** - AI摘要、智能标签、跨域关联
- **知识应用** - 语义搜索、RAG问答、辅助写作
- **本地优先** - 隐私保护、数据自主

## 系统架构

### 知识管理流水线

```
┌─────────────────────────────────────────────────────────────┐
│                    Knowledge Manager                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  输入层                                                        │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐                      │
│  │ RSS订阅  │  │ 网页抓取 │  │ GitHub  │                      │
│  └────┬────┘  └────┬────┘  └────┬────┘                      │
│       └───────────────┴────────────┘                       │
│                       ↓                                     │
│  处理层                                                       │
│  ┌──────────────────────────────────────────────┐           │
│  │  AI摘要 • 标签生成 • 向量嵌入               │           │
│  └───────────────────┬──────────────────────────┘           │
│                      ↓                                     │
│  存储层                                                       │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐                      │
│  │ Markdown│  │ChromaDB │  │ Git     │                      │
│  └────┬────┘  └────┬────┘  └────┬────┘                      │
│       └───────────────┴────────────┘                       │
│                      ↓                                     │
│  应用层                                                       │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐                      │
│  │ 搜索    │  │ RAG问答 │  │ 洞察    │                      │
│  └─────────┘  └─────────┘  └─────────┘                      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## 目录结构

```
SharedBrain/
├── knowledge/              # 知识库 (新增)
│   ├── zhihu/             # 知乎文章
│   ├── wechat/            # 微信文章
│   ├── github/            # GitHub仓库
│   ├── _meta/             # 元数据索引
│   └── _raw/              # 原始数据
│
├── config/                 # 配置 (新增子目录)
│   ├── knowledge/         # 知识管理配置
│   │   ├── sources.yaml   # 数据源
│   │   ├── tags.yaml      # 标签体系
│   │   └── ai_models.yaml # AI模型
│
├── organs/D_KnowledgeIntegration/  # 现有域 (扩展)
│   ├── services/         # 知识管理服务 (新增)
│   │   ├── storage_service.py
│   │   ├── search_service.py
│   │   └── rag_service.py
│   ├── scripts/          # 自动化脚本 (新增)
│   │   ├── fetchers/
│   │   ├── processors/
│   │   └── integrators/
│   └── ui/               # 用户界面入口 (新增)
│       ├── __init__.py
│       └── cli.py

├── ui/                   # 兼容包装层
│   └── cli.py            # 旧入口保留，逐步废弃
│
└── docs/knowledge/        # 文档 (新增)
    ├── DESIGN.md         # 本文档
    ├── QUICKSTART.md     # 快速开始
    └── API.md            # API文档
```

## 技术栈

| 组件 | 技术选择 | 说明 |
|------|----------|------|
| 抓取 | Playwright, httpx, feedparser | 多源内容抓取 |
| 处理 | Readability, Newspaper3K | 正文提取 |
| AI | Ollama (本地) + OpenAI (可选) | 摘要/嵌入 |
| 存储 | Markdown, ChromaDB | 文档+向量 |
| 检索 | BM25 + 向量 | 混合检索 |
| 应用 | LangChain | RAG框架 |

## 与 B-OS 集成

### Bos URI 支持

```bash
# 知识管理 URI 规范
bos://knowledge/search?query="多智能体"
bos://knowledge/add?source="https://..."
bos://knowledge/stats
bos://knowledge/rag?query="..."
```

### CLI 扩展

```bash
# 作为 B-OS 命令集成
bin/bos knowledge init
bin/bos knowledge fetch --source zhihu
bin/bos knowledge search "agent"
bin/bos knowledge stats
```

### 与现有系统集成

- **FactGraph**: 知识图谱数据可导入 FactGraph
- **TripleStore**: 结构化知识存储为三元组
- **ContextInjector**: 上下文注入时使用知识库检索

## 实施计划

### Phase 1: 基础设施 (1-2周)
- [x] 设计文档
- [x] 目录结构
- [ ] 配置文件
- [ ] 基础服务框架

### Phase 2: 数据获取 (2-3周)
- [ ] RSS抓取器
- [ ] 网页抓取器
- [ ] GitHub监控器
- [ ] 去重机制

### Phase 3: 知识处理 (2-3周)
- [ ] AI摘要服务
- [ ] 标签生成器
- [ ] 向量嵌入
- [ ] 索引更新

### Phase 4: 应用层 (2-3周)
- [ ] 搜索引擎
- [ ] RAG系统
- [ ] Web界面
- [x] CLI工具

### Phase 5: 集成 (1-2周)
- [ ] Bos URI集成
- [ ] 与FactGraph集成
- [ ] 与ContextInjector集成

## 配置示例

### config/knowledge/sources.yaml
```yaml
rss_feeds:
  zhihu_ai:
    url: "https://zhuanlan.zhihu.com/rss"
    category: "agent"
    enabled: true

github_repos:
  monitor:
    - "anthropics/skills"
    - "modelscope/sirchmunk"
```

### config/knowledge/tags.yaml
```yaml
tag_hierarchy:
  agent:
    - framework
    - orchestration
  memory:
    - long_term
    - vector_db
```

## 成功标准

| 指标 | 目标 |
|------|------|
| 日收集量 | >10 篇/天 |
| 检索准确率 | >80% |
| RAG准确率 | >70% |
| 响应时间 | <3秒 |

## 风险与缓解

| 风险 | 缓解措施 |
|------|----------|
| 反爬虫限制 | 代理池、限流 |
| API成本 | 本地LLM优先 |
| 数据质量 | 人工审核 |

## 参考文档

- [主设计文档](KNOWLEDGE_SYSTEM_DESIGN.md)
- [快速开始](docs/QUICKSTART.md)
- [B-OS 架构](../ARCHITECTURE.md)
- [D-KnowledgeIntegration](../organs/D_KnowledgeIntegration/)

> 注：当前正式 CLI 入口为 `python -m organs.D_KnowledgeIntegration.ui.cli`，
> 根目录 `ui/cli.py` 仅保留兼容包装。

---

**版本**: 1.0.0
**状态**: 🚧 设计阶段
**最后更新**: 2026-03-25
