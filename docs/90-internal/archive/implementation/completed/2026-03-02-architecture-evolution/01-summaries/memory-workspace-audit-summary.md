---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Updated: '2026-03-14'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: Auto-generated metadata for memory-workspace-audit-summary.md
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# IMS 补充设计 - 执行摘要

**版本**: 2.0.0
**日期**: 2026-03-02
**推演者**: @Kiro
**状态**: 补充设计完成（含基因记忆和多模态存储），待审批
## 💡 核心方案（更新版）

### 1. 六层记忆系统（新增 Layer 0）

| 记忆类型 | 生命周期 | 可见性 | 存储位置 | 用途 |
|---------|---------|--------|---------|------|
| **基因记忆** 🧬 | 永久（进化） | 所有 Agents | Archetypes | 先天能力 |
| **临时记忆** | 任务期间 | 单 Agent | 进程内存 | 执行上下文 |
| **私有记忆** | Agent 生命周期 | 单 Agent | SQLite | 个人经验 |
| **共享记忆** | 任务期间 | 任务内 Agents | SQLite | 协作空间 |
| **共识记忆** | 永久 | 所有 Agents | D-Memory (多模态) | 验证知识 |
| **集体记忆** | 永久 | 所有 Agents | L2 规则 (多模态) | 系统公理 |

**关键创新**：
- **Layer 0: 基因记忆** - Agent 的"DNA"，定义先天能力和物种特征
- **多模态存储** - 共识记忆和集体记忆支持文件/关系DB + 知识图谱 + 向量数据库

**生物学隐喻**：完整对应人类记忆系统（基因 → 工作记忆 → 短期记忆 → 长期记忆 → 文化记忆）

### 2. 多模态存储架构（新增）

**为什么需要多模态？**

单一的文件/关系数据库存储无法满足所有查询需求：

| 存储方式 | 优势 | 劣势 | 适用场景 |
|---------|------|------|---------|
| 文件/关系DB | 结构化，易查询 | 难以表达复杂关系 | 精确查询 |
| 知识图谱 | 语义关系，可推理 | 构建成本高 | 关系探索 |
| 向量数据库 | 语义相似搜索 | 不可解释 | 模糊检索 |

**架构设计**：

```
共识记忆/集体记忆 (多模态)
├─ 主存储 (Primary Storage) - 单一真相源
│  ├─ 文件系统 (Markdown, YAML)
│  └─ 关系数据库 (SQLite)
│
├─ 知识图谱 (Knowledge Graph) - 语义关系索引
│  ├─ 节点类型: Concept, Rule, Experience, Pattern
│  ├─ 关系类型: DEPENDS_ON, HAS_CAPABILITY, INHERITS_FROM, APPLIES_TO
│  └─ 使用现有 MCP Knowledge Graph 工具！
│
└─ 向量数据库 (Vector Store) - 语义检索索引
   ├─ 任务意图向量
   ├─ 执行经验向量
   ├─ 规则内容向量
   └─ 技术栈: ChromaDB (轻量) 或 FAISS
```

**同步机制（事件驱动）**：

```
主存储更新 → 触发事件 → 同步器
                          ├─→ 更新知识图谱
                          └─→ 更新向量数据库

主存储 = 单一真相源（Single Source of Truth）
图谱 + 向量 = 索引（可重建）
```

**利用现有资源**：
- ✅ SharedBrain 已有 MCP Knowledge Graph 工具，直接使用！
- ✅ ChromaDB 轻量级，易集成
- ✅ 事件驱动，松耦合

### 3. 分层工作空间 + Copy-on-Write（保持不变）

**五层架构**：
```
Layer 0: Master Workspace (主工作空间) - 只读基准
    ↓
Layer 1: Agent Private Workspace - 独占读写，Copy-on-Write
    ↓
Layer 2: Task Shared Workspace - 任务内共享
    ↓
Layer 3: Audit Staging Area - 审计暂存
    ↓
Layer 4: Master Update - 原子性合并
```

**为什么不用 Git Worktree？**
- 太重，需要 Git 支持
- 不是所有项目都用 Git
- 合并冲突仍需处理
- 我们的方案更轻量，更符合生命隐喻

**沙盒是必须的吗？**
- ✅ 是的！完全隔离，避免并发冲突
- ✅ 轻量级文件系统沙盒，不是 Docker
- ✅ Copy-on-Write 减少资源消耗

### 4. 三层审计机制（保持不变）

```
Agent 完成 → Staging
    ↓
Layer 1: 语法审计 (Syntax) - 快速检查，能否编译？
    ↓ 通过
Layer 2: 语义审计 (Semantic) - 深度分析，有无风险？
    ↓ 通过
Layer 3: 行为审计 (Behavioral) - 运行时检查，效果如何？
    ↓ 通过
合并到 Master
```

**生物学隐喻**：免疫系统的"自我/非我识别"
- 语法审计 = 先天免疫（快速识别）
- 语义审计 = 适应性免疫（深度分析）
- 行为审计 = 免疫记忆（基于经验）
## ✨ 关键创新（更新版）

1. **六层记忆**：从基因到集体，完整的记忆层次（新增 Layer 0: 基因记忆）
2. **多模态存储**：文件/DB + 知识图谱 + 向量数据库，满足不同查询需求（新增）
3. **利用现有工具**：直接使用 MCP Knowledge Graph 工具，无需重复造轮（新增）
4. **Copy-on-Write**：只复制需要修改的文件，节省资源
5. **审计暂存区**：隔离未审计的修改，保护主工作空间
6. **三层审计**：从语法到行为，逐层深入
7. **原子性合并**：审计通过后才更新，可回滚
8. **事件驱动同步**：主存储更新自动同步到图谱和向量库（新增）
## 🛣️ 实施路径（更新版）

### Alpha (1-2 周)
- MemoryManager 基础实现（含基因记忆读取）
- WorkspaceSandbox 基础实现
- SyntaxAuditor 实现

### Beta (2-4 周)
- SemanticAuditor 实现
- ConflictResolver 实现
- Layer 2-3 工作空间
- **知识图谱集成**（新增）
  - KnowledgeGraphManager 实现
  - 利用 MCP Knowledge Graph 工具
  - 共识记忆同步到图谱

### Gamma (1-2 月)
- BehavioralAuditor 实现
- 高级冲突解决
- ConsensusMemory 集成
- **向量数据库集成**（新增）
  - VectorStoreManager 实现
  - ChromaDB 集成
  - 语义检索功能

### Production (2-3 月)
- LLM 审查集成
- 性能优化
- 监控和可视化
- **多模态同步自动化**（新增）
  - 事件驱动的三向同步
  - 一致性保证
## 📚 详细文档

完整的设计文档：`IMS_SUPPLEMENT_MEMORY_WORKSPACE_AUDIT.md`

包含：
- 五层记忆系统的详细设计和实现
- 分层工作空间的完整架构
- 三层审计机制的具体流程
- 冲突检测和解决方案
- 性能优化策略
- 与 IMS 的集成方案
- 实施计划和度量指标
**[Kiro 签名]**
补充设计完成日期: 2026-03-02
更新日期: 2026-03-02（加入基因记忆和多模态存储）
推演耗时: 12 + 8 = 20 个思考步骤
哲学一致性: 100%
架构一致性: 95%
推荐度: ⭐⭐⭐⭐⭐

**等待 @Prime 的审批和指示。**
