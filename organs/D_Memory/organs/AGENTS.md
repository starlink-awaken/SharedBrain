---
Type: LeafNavigator
Layer: L3
Domain: d-memory
Module: organs
Status: ACTIVE
Updated: 2026-03-09
Authority: 2
Compiled-From: []
Keywords: [memory-impl, unified-api, role-memory, session, vector, knowledge-graph, NKS, embedding, sifter, sandbox]
---

# D-Memory/organs — 记忆引擎实现层

> **L3 叶节点**：D-Memory 模块的全部核心实现。42 个 Python 文件，含 6 个子目录。
> Agent 在此处完成 **语义记忆、角色管理、知识图谱、会话存储、向量检索、认知筛选** 等记忆功能的读写。

---

## ⚡ 快查

- 所有外部调用入口 → `unified_memory_api.py`
- 向量语义检索 → `vector_memory_gateway.py`
- 认知管家 (Think-and-Rank) → `services/memory_sifter.py`
- 上下文沙箱 (Context Mode) → `services/context_sandbox.py`
- 角色记忆 → `role_memory_manager.py` + `role_memory_model.py`
- 代码结构化提取 → `nks/tree_sitter_extractor.py`
- 知识图谱 → `knowledge_graph_engine.py` + `fact_graph.py`
- 嵌入向量生成 → `embedding_engine.py`

## 🗺️ 位置与职责

```
SharedBrain/
└── organs/D-Memory/             ← L2 模块根（AGENTS.md 在此）
    └── organs/                  ← 你在这里（L3 实现层）
        ├── core/                ← 核心索引与知识图谱引擎
        ├── nks/                 ← 神经知识存储（Neural Knowledge Store）
        ├── models/              ← 数据模型（纯结构，无业务逻辑）
        ├── services/            ← 对外服务接口
        ├── adapters/            ← 外部存储适配器（向量DB、Redis等）
        └── utils/               ← 工具函数
```

**职责边界**：记忆层的唯一实现地。所有持久化、检索、角色记忆操作必须通过此层 API（`unified_memory_api.py`）进行，禁止绕过。

---

## 📁 路由表

### 按任务类型路由

| 任务类型 | 目标文件 | 说明 |
|----------|---------|------|
| 统一记忆 API | `unified_memory_api.py` | **入口文件**，并行查询，Agentic 记忆管理 (forget, store) |
| URI 注册接缝 | `uri_registrar.py` | `bos://memory/*` 路由由 D-Memory 自己注册 |
| 记忆网关 | `memory_gateway.py` | 内部路由分发 |
| 记忆管理器 | `memory_manager.py` | 主权/挂载视图与 Layer 0-4 读写；不拥有 HoloMemory / FactGraph / NKS 的内部存储实现 |
| 向量记忆 | `vector_memory_gateway.py` | 向量相似度检索 |
| 全息记忆 | `holo_memory.py` | WM/LTM 生命周期；图谱辅助方法仅委托给 `FactGraph`，不拥有结构化事实存储 |
| 知识图谱 | `knowledge_graph_engine.py`, `fact_graph.py` | 图谱引擎 + 结构化事实的存储/查询所有权 |
| 知识蒸馏 | `knowledge_distiller.py` | 长期记忆压缩 |
| 嵌入引擎 | `embedding_engine.py` | 向量嵌入生成 |
| 信息流水线 | `information_pipeline.py` | 记忆写入流水线 |
| 跨域分析 | `cross_domain_analyzer.py` | 跨记忆域关联分析 |
| 角色管理 | `role_manager.py`, `role_profile.py` | 角色定义与档案 |
| 角色记忆 | `role_memory_manager.py`, `role_memory_model.py` | 角色专属记忆 |
| 角色缓存 | `role_cache.py` | 热角色缓存层 |
| 角色运行时 | `role_runtime_state.py` | 运行时状态快照 |
| 角色存储 | `role_storage.py` | 持久化后端 |
| 会话存储 | `session_storage.py`, `enhanced_session.py` | 会话 CRUD |
| 会话能量 | `session_energy.py` | EU 计量（与 D-Economy 联动） |
| 会话适配 | `session_adapter.py` | 会话→记忆适配层 |
| 记忆同步 | `sync_engine.py` | 多副本同步 |
| 智能缓存 | `smart_cache.py` | 自适应缓存策略 |
| 检查点 | `checkpoint_manager.py` | 记忆状态检查点 |
| 原型加载 | `archetype_loader.py` | 加载角色原型 |
| 配置 | `config.py` | 记忆层配置参数 |
| 输出整形 | `output_reshaper.py` | 统一输出格式 |
| 记忆适配器 | `memory_synapse_adapter.py` | Synapse↔Memory 桥接 |
| 认知管家 | `services/memory_sifter.py` | 执行 Think-and-Rank 过滤，提升上下文效用 |
| 上下文沙箱 | `services/context_sandbox.py` | 存放大型轨迹/日志，支持片段级召回 |
| NKS 子系统 | `nks/` | 神经知识存储与索引/查询引擎；不替代 `HoloMemory` 的 WM/LTM 或 `FactGraph` 的事实图所有权 |

### 按子目录路由

| 子目录 | 职责 | 何时进入 |
|--------|------|----------|
| `core/` | 增量索引、文档/代码提取、图存储、影响分析 | 修改知识索引/提取逻辑 |
| `nks/` | 神经知识存储：索引、查询、压缩、版本控制 | NKS 相关功能修改 |
| `models/` | 纯数据模型（Pydantic/dataclass，无副作用） | 修改数据结构 |
| `services/` | 对外暴露的服务接口（REST/RPC 层） | 修改接口契约 |
| `adapters/` | 外部存储适配（向量DB、关系DB、缓存） | 新增/切换存储后端 |
| `utils/` | 纯工具函数：序列化、哈希、格式转换 | 添加工具函数 |

---

## ✍️ 操作规范

### 文件命名规则

```
# 模式1：功能_类型
memory_manager.py          # 资源名 + 动词名词后缀
knowledge_graph_engine.py  # 领域 + 描述 + _engine
embedding_engine.py

# 模式2：主题_子功能
role_manager.py            # role_ 前缀 = 角色子系统文件
role_memory_manager.py
role_memory_model.py       # _model 后缀 = 纯数据模型
role_profile.py
role_cache.py
role_runtime_state.py      # _state 后缀 = 运行时状态

# 模式3：会话子系统
session_storage.py         # session_ 前缀 = 会话子系统
session_energy.py
session_adapter.py
enhanced_session.py        # enhanced_ 前缀 = 增强版实现

# 模式4：gateway/adapter 模式
memory_gateway.py          # _gateway 后缀 = 路由分发层
vector_memory_gateway.py   # 具体实现带前缀描述
memory_synapse_adapter.py  # _adapter 后缀 = 适配层
```

### 新增文件步骤

1. **选择子目录**：
   - 数据定义 → `models/`
   - 存储后端 → `adapters/`
   - 对外接口 → `services/`
   - 工具函数 → `utils/`
   - 核心业务逻辑 → 根目录
2. **命名参考**：同模式前缀（`role_`, `session_`, `*_engine`, `*_gateway`）
3. **注册到 API**：新服务必须在 `unified_memory_api.py` 中暴露
4. **更新本文件**路由表

### 禁止事项

- ❌ `models/` 中禁止包含 I/O 或网络操作
- ❌ 禁止绕过 `unified_memory_api.py` 直接调用内部实现
- ❌ 禁止在此处直接持久化到 D-Excretion 管辖范围（通过 API 发送清理事件）
- ❌ `utils/` 中禁止包含状态（无副作用原则）

---

## 🔗 依赖关系

### 此模块依赖

```python
# 上游（只读）
nucleus.Z_Microkernel.organs     # 微内核基础服务
nucleus.Z_Core.L0_Genome         # 基础公理（只读）

# 外部
httpx, ollama                    # 认知筛选 (Sifter)
tree-sitter                      # 代码结构化提取
chromadb, faiss, pgvector        # 向量存储后端
redis                            # 缓存层
sqlalchemy                       # 关系型存储
sentence_transformers            # 嵌入模型
```

### 被以下依赖

```python
organs.D_Execution.organs        # 执行时读写任务记忆
organs.D_Logos.organs            # 文档索引存入记忆
organs.D_Economy.organs          # 读取 session_energy EU 计量
bos_daemon.server                # 暴露记忆查询 API
```

---

## ✅ 验证与测试

```bash
# 运行 D-Memory 所有测试
python3 -m pytest tests/unit/organs/D-Memory/ --timeout=60 -q

# 运行单个测试
python3 -m pytest tests/unit/organs/D-Memory/test_<module>.py -v

# Lint 检查
ruff check organs/D-Memory/organs/

# 验证 AGENTS.md 本身
python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Memory/organs/AGENTS.md
```

### 测试文件位置

```
tests/unit/organs/D-Memory/
└── test_<filename>.py      # 一对一镜像，加 test_ 前缀
```

---

## 📚 文档位置

| 类型 | 位置 |
|------|------|
| 架构设计（ADR） | `docs/90-internal/` |
| NKS 协议规范 | `docs/50-reference/` |
| 记忆使用示例 | `docs/archive/legacy_20260428/demos/` (memory-management 分类) |

---

## 🔄 如何更新本文件

新增文件/子目录时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Memory/organs/AGENTS.md`
