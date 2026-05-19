---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain AI 知识管理系统 - 设计文档

> **项目类型**: 个人/小型团队 AI 知识管理与整合系统
> **设计原则**: 本地优先、成本敏感、易用性优先
> **版本**: 1.0.0
> **日期**: 2026-03-25

---

## 1. 系统概述

SharedBrain 是一个面向个人和小型团队的 AI 知识管理系统，专注于 AI 领域知识的收集、整合和应用。

### 核心价值

- **自动化知识收集** - RSS订阅、网页抓取、GitHub监控
- **智能知识整合** - AI摘要、标签分类、跨域关联
- **高效知识检索** - 混合检索、RAG问答、语义搜索
- **本地隐私保护** - 数据自主、本地优先、可选云端

### 当前状态

- **已收集**: 41篇AI相关文章
- **覆盖领域**: Agent框架、记忆系统、技能扩展、上下文管理
- **数据源**: 知乎、微信、GitHub
- **目录结构**: docs/docs/knowledge/{zhihu,wechat,github}/

---

## 2. 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    SharedBrain AI 知识管理系统                 │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  知识获取层  │  │  知识存储层  │  │  知识应用层  │         │
│  ├─────────────┤  ├─────────────┤  ├─────────────┤         │
│  │ • RSS订阅   │  │ • Markdown  │  │ • 语义搜索  │         │
│  │ • 网页抓取  │  │ • 向量库    │  │ • RAG检索   │         │
│  │ • GitHub监控│  │ • 关系图谱  │  │ • 问答系统  │         │
│  │ • AI摘要    │  │ • Git版本   │  │ • 写作辅助  │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│         ↓                ↓                ↓                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              整合引擎 (KnowledgeIntegrator)          │   │
│  │  • 跨域关联  • 趋势分析  • 洞察生成  • 知识蒸馏   │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. 目录结构

```
SharedBrain/
├── docs/docs/knowledge/                   # 知识库 (已有)
│   ├── zhihu/                   # 知乎文章
│   ├── wechat/                  # 微信文章
│   ├── github/                  # GitHub仓库
│   ├── _meta/                   # 新增：元数据索引
│   │   ├── index.json           # 全局索引
│   │   ├── tags.json            # 标签映射
│   │   └── stats.json           # 统计信息
│   └── _raw/                    # 新增：原始抓取数据
│       ├── zhihu/
│       ├── wechat/
│       └── github/
│
├── scripts/                     # 新增：自动化脚本
│   ├── fetchers/                # 抓取脚本
│   │   ├── rss_zhihu.py
│   │   ├── rss_wechat.py
│   │   └── github_monitor.py
│   ├── processors/              # 处理脚本
│   │   ├── summarizer.py        # AI摘要
│   │   ├── tagger.py            # 标签生成
│   │   └── indexer.py           # 索引更新
│   └── integrators/             # 整合脚本
│       ├── cross_domain.py
│       └── trend_analyzer.py
│
├── services/                    # 新增：服务层
│   ├── storage_service.py       # 存储服务
│   ├── search_service.py        # 搜索服务
│   └── rag_service.py           # RAG服务
│
├── api/                         # 新增：API接口
│   ├── search.py
│   ├── query.py
│   └── admin.py
│
├── ui/                          # 新增：用户界面
│   ├── cli.py                   # 命令行工具
│   └── web.py                   # Web界面 (Streamlit)
│
├── tests/                       # 新增：测试
│   ├── test_fetchers.py
│   ├── test_search.py
│   └── test_rag.py
│
├── config/                      # 新增：配置
│   ├── sources.yaml             # 数据源配置
│   ├── tags.yaml                # 标签定义
│   └── ai_models.yaml           # AI模型配置
│
├── docs/                        # 新增：文档
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── USER_GUIDE.md
│
└── KNOWLEDGE_SYSTEM_DESIGN.md   # 本文件
```

---

## 4. 技术栈

| 层级 | 技术选择 | 说明 |
|------|----------|------|
| **抓取** | Playwright, httpx, feedparser | 多源内容抓取 |
| **处理** | Readability, Newspaper3K | 正文提取 |
| **AI** | Ollama (本地) + OpenAI (可选) | 摘要/分类/嵌入 |
| **存储** | Markdown, ChromaDB, Git | 文档+向量+版本 |
| **检索** | BM25, sentence-transformers | 混合检索 |
| **应用** | LangChain, Streamlit | RAG+UI |
| **语言** | Python 3.10+ | 主开发语言 |

---

## 5. 核心模块设计

### 5.1 知识获取层

**功能：**
- RSS订阅管理 (知乎专栏、微信公众号、GitHub Releases)
- 网页内容抓取 (支持反爬虫)
- GitHub仓库监控 (star数变化、新版本发布)
- AI自动摘要和标签生成

**抓取策略：**
```python
# 伪代码
class Fetcher:
    def fetch(self, source):
        # 1. 检查更新
        # 2. 下载内容
        # 3. 去重判断
        # 4. 存储原始数据
        # 5. 触发处理流程
```

### 5.2 知识存储层

**Markdown模板：**
```markdown
---
title: "文章标题"
source: "https://..."
source_type: "zhihu/wechat/github"
tags: ["agent", "memory", "llm"]
date: "2026-03-25"
collected: "2026-03-25"
author: "作者"
related: ["file1.md", "file2.md"]
embedding_id: "uuid"
---

## 核心观点

## 关键技术

## 应用场景

## 相关阅读
```

**存储方案：**
- **Markdown文件** - 人类可读，Git友好
- **ChromaDB** - 本地向量存储
- **NetworkX** - 知识图谱
- **Git** - 版本控制

### 5.3 知识应用层

**检索流程：**
```
用户查询
    ↓
混合检索 (BM25 + 向量)
    ↓
结果重排序
    ↓
RAG生成回答
    ↓
引用来源展示
```

### 5.4 整合引擎

**功能：**
- **跨域关联分析** - 发现不同领域知识的关联
- **趋势检测** - 按时间分析话题热度变化
- **洞察生成** - AI辅助的知识洞察
- **知识蒸馏** - 提取核心原则和最佳实践

---

## 6. 配置文件

### config/sources.yaml
```yaml
rss_feeds:
  zhihu_agent:
    url: "https://zhuanlan.zhihu.com/rss..."
    category: "agent"
    update_interval: 3600

  wechat_tech:
    url: "https://mp.weixin.qq.com/..."
    category: "wechat"

github_repos:
  monitor:
    - "anthropics/skills"
    - "bytedance/trae-agent"
    - "modelscope/sirchmunk"

processing:
  max_articles_per_batch: 20
  ai_summary: true
  auto_tag: true
```

### config/tags.yaml
```yaml
tag_hierarchy:
  agent:
    - framework
    - orchestration
    - multi_agent
  memory:
    - long_term
    - vector_db
    - knowledge_graph
  skills:
    - extension
    - prompt
    - meta_skill
```

---

## 7. 工作流设计

### 知识收集工作流
```
1. RSS/GitHub监控 → 新内容检测
2. 内容抓取 → 去重判断
3. AI摘要 → 标签生成
4. 人工审核 (可选) → 分类归档
5. 索引更新 → 向量嵌入
```

### 知识查询工作流
```
1. 用户输入查询
2. 混合检索 (BM25 + 向量语义)
3. 结果重排序
4. RAG生成回答
5. 展示引用来源
```

---

## 8. 实施路线图

### Phase 1: 基础设施 (1-2周)
- [x] 目录结构设计
- [ ] 抓取脚本框架
- [ ] 存储服务实现
- [ ] 基本CLI工具

### Phase 2: 知识处理 (2-3周)
- [ ] AI摘要集成 (Ollama)
- [ ] 自动标签生成
- [ ] 向量嵌入 (ChromaDB)
- [ ] 元数据索引

### Phase 3: 检索应用 (2-3周)
- [ ] 混合搜索引擎
- [ ] RAG系统 (LangChain)
- [ ] Web界面 (Streamlit)
- [ ] 问答系统

### Phase 4: 整合分析 (持续)
- [ ] 跨域关联分析
- [ ] 趋势检测
- [ ] 洞察报告生成
- [ ] 知识蒸馏

---

## 9. 成功标准

| 指标 | 目标 |
|------|------|
| **知识收集** | 每日 >10 篇高质量文章 |
| **检索准确率** | 语义搜索 >80% |
| **RAG质量** | 引用准确率 >70% |
| **响应时间** | 查询 <3秒 |
| **存储成本** | 本地存储 <10GB |

---

## 10. 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| **反爬虫限制** | 高 | 代理池、请求限流、备用数据源 |
| **API成本** | 中 | 本地LLM优先、缓存机制 |
| **数据质量** | 中 | 人工审核、质量评分 |
| **维护成本** | 低 | 自动化、CI/CD |

---

## 附录：关键代码示例

### AI摘要服务
```python
# services/summary_service.py
import ollama

class SummaryService:
    def summarize(self, content: str) -> dict:
        response = ollama.generate(
            model="qwen:14b",
            prompt=f"""
请总结以下AI技术文章，返回JSON格式：
{{
    "summary": "核心摘要",
    "key_points": ["要点1", "要点2"],
    "tags": ["tag1", "tag2"]
}}

文章内容：
{content[:4000]}
"""
        )
        return json.loads(response['response'])
```

### 混合检索
```python
# services/search_service.py
class SearchService:
    def search(self, query: str, top_k: int = 5) -> list:
        # BM25检索
        bm25_results = self.bm25_search(query, top_k*2)

        # 向量检索
        vector_results = self.vector_search(query, top_k*2)

        # 融合排序
        merged = self.merge_and_rank(bm25_results, vector_results)

        return merged[:top_k]
```

---

**文档版本**: 1.0.0
**最后更新**: 2026-03-25
**维护者**: SharedBrain Team
