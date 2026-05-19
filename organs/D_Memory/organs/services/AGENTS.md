---
Type: DomainNavigator
Layer: L3
Domain: D-Memory.services
Status: ACTIVE
Updated: 2026-03-26
Authority: 3
Keywords: [services, memory, storage, search, knowledge]
---

# 🧠 D-Memory/organs/services/ — Memory Services

## 📁 路由表

| 文件 | 职责 | 说明 |
|------|------|------|
| `memory_sifter.py` | 记忆筛选服务 | 智能筛选和整理记忆 |
| `context_sandbox.py` | 上下文沙箱 | 安全的上下文管理 |
| `prompts.py` | 提示词服务 | 提示词模板管理 |
| `search_service.py` | 搜索服务 | 混合检索（BM25 + 向量） |
| `storage_service.py` | 存储服务 | 知识文件存储和版本管理 |

## 服务说明

### SearchService
提供混合检索能力：
- **向量检索**: 基于 ChromaDB 的语义搜索
- **BM25 检索**: 关键词匹配
- **混合检索**: 融合两种检索结果

### StorageService
知识库存储服务：
- 文章存储和加载
- 元数据管理（frontmatter）
- 索引维护
- 统计信息生成

## 依赖

- `chromadb`: 向量数据库
- `frontmatter`: Markdown 元数据管理


## 🗺️ 位置与职责
TBD

## 📁 路由表
TBD

## ✍️ 操作规范
TBD

## 🔗 依赖关系
TBD

## ✅ 验证与测试
TBD

## 📚 文档位置
TBD

## 🔄 如何更新本文件
TBD
