---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Memory
Status: ACTIVE
Updated: 2026-03-14
Authority: 3
Compiled-From: []
Keywords: [memory, knowledge, NKS, CRDT, ORSet, FactGraph, sync]
---

# 🧠 D-Memory — 知识存储与检索域

## ⚡ 快查

- 统一记忆操作入口 → `organs/unified_memory_api.py`
- 分布式一致性 (CRDT) → `organs/core/crdt_engine.py` (OR-Set)
- 事实图同步 (P2P) → `organs/fact_graph.py` (Stimulated Sync)
- 向量语义检索 → `organs/vector_memory_gateway.py`
- 知识图谱 → `organs/knowledge_graph_engine.py`

## 🗺️ 位置与职责

> `organs/D-Memory/` 是 B-OS 的记忆层，管理知识图谱 (NKS)、分布式无冲突事实同步 (CRDT)、向量检索、事实图以及会话持久化。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/fact_graph.py` | 事实图：支持受激同步 (Stimulated Sync)，自动通过 P2P 广播 Fact | 修改事实存储、同步触发 |
| `organs/core/crdt_engine.py` | CRDT 核心：实装 OR-Set 算法，确保跨节点知识最终一致性 | 修改冲突合并逻辑 |
| `organs/core/crdt.py` | 基础 CRDT：提供 LWW-Element-Set 原始实现 | 使用简单 LWW 逻辑 |
| `organs/embedding_engine.py` | 向量嵌入生成与管理 | 修改嵌入模型、向量化策略 |

| `organs/knowledge_graph_engine.py` | 知识图谱引擎核心 | 修改图结构、关系推理 |
| `organs/memory_gateway.py` | 记忆域统一入口 API | 修改对外存储接口 |
| `organs/uri_registrar.py` | Memory 域自有 URI 注册接缝 | 调整 `bos://memory/*` 路由注册 |
| `organs/lifecycle_engine.py` | 记忆生命周期引擎 | 实现基于遗忘曲线的自动遗忘与固化 |
| `organs/archiver.py` | 记忆归档器 | 实现热数据 (LanceDB) 到冷数据 (Git) 的迁移 |
| `organs/memory_manager.py` | 记忆生命周期管理 | 修改记忆存取、淘汰策略 |
| `organs/unified_memory_api.py` | 统一记忆 API 抽象 | 修改跨后端统一接口 |
| `organs/vector_memory_gateway.py` | 向量记忆网关 | 修改向量检索、相似度搜索 |
| `organs/archetype_loader.py` | 原型模板加载器 | 修改角色原型定义与加载 |
| `organs/checkpoint_manager.py` | 检查点管理器 | 修改状态持久化、快照逻辑 |
| `organs/enhanced_session.py` | 增强型会话状态 | 修改会话上下文管理 |
| `organs/session_adapter.py` | 会话适配器 | 修改会话后端适配 |
| `organs/session_storage.py` | 会话存储实现 | 修改会话持久化后端 |
| `organs/session_energy.py` | 会话能量追踪 | 修改会话级资源计量 |
| `organs/role_manager.py` | 角色生命周期管理器 | 修改角色创建/销毁逻辑 |
| `organs/role_memory_manager.py` | 角色记忆管理器 | 修改角色专属记忆 |
| `organs/role_memory_model.py` | 角色记忆数据模型 | 修改角色记忆数据结构 |
| `organs/role_profile.py` | 角色画像定义 | 修改角色画像字段 |
| `organs/role_runtime_state.py` | 角色运行时状态 | 修改角色运行态管理 |
| `organs/role_storage.py` | 角色存储后端 | 修改角色持久化实现 |
| `organs/role_cache.py` | 角色缓存层 | 修改角色热数据缓存 |
| `organs/fact_graph.py` | 事实图（轻量知识图） | 修改事实存储、图查询 |
| `organs/holo_memory.py` | 全息记忆（关联记忆） | 修改关联检索逻辑 |
| `organs/cross_domain_analyzer.py` | 跨域知识分析器 | 修改跨域知识关联分析 |
| `organs/knowledge_distiller.py` | 知识蒸馏器 | 修改知识提炼、压缩逻辑 |
| `organs/smart_cache.py` | 智能缓存 | 修改缓存策略、失效规则 |
| `organs/sync_engine.py` | 数据同步引擎 | 修改记忆同步协议 |
| `organs/core/crdt.py` | CRDT 记忆同步核心 | 为跨节点一致性提供 LWW-Element-Set |
| `organs/version_control.py` | 记忆版本控制 | 知识版本管理 |

| `organs/information_pipeline.py` | 信息处理管道 | 修改信息流转逻辑 |
| `organs/output_reshaper.py` | 输出格式重塑器 | 修改记忆输出格式 |
| `organs/config.py` | 域配置 | 修改记忆域配置参数 |
| `organs/main_controller.py` | 域主控制器 | 修改域级生命周期 |
| `organs/memory_synapse_adapter.py` | 记忆突触适配器 | 修改 LLM ↔ 记忆桥接 |
| `organs/nks/` | Neural Knowledge Store 核心实现 | 修改 NKS 存储引擎、索引 |
| `organs/adapters/` | 外部存储适配器（向量DB、图DB等） | 修改存储后端适配 |
| `organs/core/` | 核心抽象与接口 | 修改核心协议定义 |
| `organs/services/` | 服务层 | 修改服务封装 |
| `organs/models/` | 数据模型 | 修改模型定义 |
| `organs/utils/` | 工具函数 | 修改工具函数 |
| `data/` | 域数据文件（图数据、种子知识） | 读取/修改域级数据 |
| `rules/` | 域规则文件 | 修改域级规则 |
| `migrations/` | 存储迁移脚本 | 执行/修改数据迁移 |

### NKS 子模块速查 (`organs/nks/`)

| 文件 | 职责 |
|------|------|
| `graph_store.py` | 图存储后端 |
| `graphusion_engine.py` | 图融合引擎 |
| `query_engine.py` | 图查询引擎 |
| `query_cache.py` | 查询结果缓存 |
| `semantic_search.py` | 语义搜索 |
| `incremental_indexer.py` | 增量索引器 |
| `impact_analyzer.py` | 知识影响分析 |
| `agent_file_system.py` | Agent 文件系统抽象 |
| `agentfs_adapter.py` | AgentFS 适配器 |
| `policy_parser.py` | 访问策略解析 |
| `monitor.py` | NKS 监控 |
| `parallel_extractor.py` | 并行知识提取 |
| `axiom_extractor.py` | 公理提取器 |
| `code_extractor.py` | 代码知识提取 |
| `doc_extractor.py` | 文档知识提取 |
| `tree_sitter_extractor.py` | AST 级代码解析 |
| `smart_test_selector.py` | 智能测试选择器 |

## ✍️ 操作规范

### 命名规范

- 记忆后端适配器: `organs/adapters/<backend>_adapter.py`
- 数据模型: `organs/models/<entity>_model.py` 或 `organs/models/<entity>.py`
- 测试文件: `tests/unit/organs/D-Memory/test_<module>.py`

### 约束

1. **NKS 是核心**: 知识图谱操作通过 `nks/query_engine.py` 和 `nks/graph_store.py`，不要绕过
2. **角色隔离**: 角色记忆通过 `role_memory_manager.py` 管理，不同角色的记忆空间严格隔离
3. **向量操作**: 嵌入生成统一经由 `embedding_engine.py`，不要在其他模块直接调用嵌入 API
4. **版本安全**: 知识图变更需通过 `version_control.py` 创建版本快照
5. **缓存失效**: 修改底层存储后必须通过 `smart_cache.py` 失效相关缓存

## 🔗 依赖关系

- **依赖于**: 向量数据库（外部）, 图数据库（外部）, `D-Execution`（任务上下文）
- **被依赖于**: `D-Gateway`（NKS-MCP 桥接）, `D-Execution`（记忆检索）, `D-Logos`（文档索引）
- **对外接口**: `organs/unified_memory_api.py`, `organs/memory_gateway.py`

## ✅ 验证与测试

```bash
# 运行 D-Memory 全部测试
python3 -m pytest tests/unit/organs/D-Memory/ -q --override-ini="addopts=" --timeout=60

# NKS 子模块测试
python3 -m pytest tests/unit/organs/D-Memory/nks/ -q --override-ini="addopts=" --timeout=60

# 核心记忆组件测试
python3 -m pytest tests/unit/organs/D-Memory/test_memory_gateway.py \
  tests/unit/organs/D-Memory/test_holo_memory.py \
  tests/unit/organs/D-Memory/test_fact_graph_contract.py \
  -q --override-ini="addopts=" --timeout=60

# 角色记忆测试
python3 -m pytest tests/unit/organs/D-Memory/test_role_manager.py \
  tests/unit/organs/D-Memory/test_role_memory_manager.py \
  -q --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- 域说明: `README.md`
- NKS 内部文档: `organs/nks/` 内各模块 docstring
- 工具使用示例: 参见各 `_adapter.py` 文件注释

## 🔄 如何更新本文件

新增记忆子系统时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Memory/AGENTS.md`
