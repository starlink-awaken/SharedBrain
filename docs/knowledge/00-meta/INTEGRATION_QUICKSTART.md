---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Knowledge 数据上游集成 - 快速开始

## 📋 概述

新整理的 `docs/docs/knowledge/` 目录可以作为 D_KnowledgeIntegration 的数据上游，实现：

- **自动收割**: 解析 Markdown 文件，提取元数据和内容
- **向量索引**: 语义搜索相关知识
- **三元组提取**: 构建知识关系图谱
- **上下文注入**: 动态注入相关知识到 Agent Workers

## 🚀 5分钟快速集成

### Step 1: 验证知识目录

```bash
cd /Volumes/Work/Workspace/SharedBrain
ls -la docs/docs/knowledge/00-meta/README.md
ls -la docs/docs/knowledge/02-skills/theory/
```

### Step 2: 运行测试

```bash
cd /Volumes/Work/Workspace/SharedBrain
pytest organs/D_KnowledgeIntegration/tests/test_knowledge_upstream.py -v
```

### Step 3: 创建简单的知识收割器

```python
# quick_test.py
from pathlib import Path
import frontmatter

# 加载知识文件
knowledge_root = Path("docs/docs/knowledge/")
sample_file = knowledge_root / "02-skills/theory/anthropic_skills_essence.md"

# 解析文章
post = frontmatter.load(sample_file)

print(f"标题: {post.metadata.get('来源', 'Unknown')}")
print(f"标签: {post.metadata.get('tags', [])}")
print(f"内容长度: {len(post.content)} 字符")
print(f"核心观点: {post.content[:200]}...")
```

### Step 4: 测试向量搜索 (简化版)

```python
# 使用现有的向量搜索适配器
from organs.D_KnowledgeIntegration.services.vector_search_adapter import VectorSearchAdapter

adapter = VectorSearchAdapter()
results = adapter.search("什么是 Skills 系统？", top_k=3)
for r in results:
    print(f"相关度: {r['similarity']:.2f}")
    print(f"路径: {r['path']}")
```

## 📊 数据流图

```
docs/docs/knowledge/ (本地 Markdown 文件)
    ↓ KnowledgeHarvester (解析)
FactGraph (三元组 + 向量)
    ↓ KnowledgeQueryService (搜索)
ContextInjector (注入)
    ↓
Agent Workers (使用)
```

## 🔧 配置

在 `config/knowledge_integration.yaml` 添加:

```yaml
knowledge:
  root: "/Volumes/Work/Workspace/SharedBrain/knowledge"
  enabled: true

harvester:
  ignore_patterns: ["00-meta/*", "_*"]

indexing:
  auto_reindex: true
  interval: 3600  # 1小时
```

## 📈 预期效果

- **收割速度**: 50+ 篇文章 < 1秒
- **索引速度**: 向量索引 < 5秒
- **搜索延迟**: 语义搜索 < 100ms
- **注入效率**: 上下文注入 < 50ms

## 🎯 下一步

1. ✅ 验证知识目录结构
2. ⏳ 实现完整 KnowledgeHarvester
3. ⏳ 集成到现有服务
4. ⏳ 添加实时监控
5. ⏳ 性能优化

详细方案请查看: [KNOWLEDGE_INTEGRATION_PLAN.md](./KNOWLEDGE_INTEGRATION_PLAN.md)

---

**快速开始 | 2026-03-25**
