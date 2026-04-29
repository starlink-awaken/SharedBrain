---
Type: Prototype
Status: ACTIVE
Version: 1.0.0
Layer: D-Logos
Prototype: CodeStructure
Purpose: 为 AI Agent 提供代码结构和文件组织的快速查找索引
Tags:
- agent-index
- code-structure
- quick-reference
Owner: '@Prime'
Constraint: '[!!] GOVERNANCE'
Summary: 'Code structure documentation prototype template'
Authority: organs/D-Logos/AGENTS.md
---

# CodeStructure - 代码结构原型

**版本**: 1.0.0
**用途**: AI Agent 快速查找代码结构和文件组织
**更新频率**: 按需刷新（默认 TTL: 3600 秒）

---

## 访问方式

### BOS-URI

```
bos://logos/index/code_structure
```

### Python API

```python
from organs.D_Logos.agent_index_provider import AgentIndexProvider

index = AgentIndexProvider()
structure = index.get_code_structure()
```

---

## 目录结构概览

### 根级结构

```
SharedBrain/
├── docs/archive/root_cleanup_20260428/SOUL.md                    # 数字生命宪法
├── README.md                  # 系统入口
├── CLAUDE.md                  # AI 编程规范
├── nucleus/                   # 细胞核（核心）
│   ├── Z-Core/               # 绝对集权
│   ├── Z-Microkernel/        # 微内核
│   └── Z-Spore/              # 生命种子
│       ├── dna/              # 基因组（公理）
│       └── archetypes/       # 原型库
├── organs/                    # 功能域（器官）
│   ├── D-Execution/          # 执行域
│   ├── D-Economy/            # 能量代谢域
│   ├── D-Memory/             # 记忆域
│   ├── D-Immunity/           # 免疫域
│   ├── D-Logos/              # 逻各斯域（本文档）
│   ├── D-Gateway/            # 网关域
│   ├── D-Genesis/            # 创生域
│   └── D-Excretion/          # 排泄域
├── docs/                      # 文档体系（历史位置）
│   ├── 00-overview/          # 项目概览
│   ├── 20-architecture/      # 系统架构
│   └── tools/                # 文档对齐工具（已迁移到 D-Logos）
└── docs/archive/root_cleanup_20260428/MEMORY/                    # 记忆存储
```

---

## 核心模块索引

### 细胞核（nucleus/）

| 模块 | 路径 | 说明 | Agent 关键词 |
|------|------|------|--------------|
| Z-Core | `nucleus/Z-Core/` | 绝对集权，最高权力 | "最高权力", "prime", "集权" |
| Z-Microkernel | `nucleus/Z-Microkernel/` | 微内核，路由和协调 | "微内核", "路由", "协调" |
| Z-Spore | `nucleus/Z-Spore/` | 生命种子，基因组和原型 | "基因组", "公理", "原型", "archetype" |

### 功能域（organs/）

| 域 | 路径 | 核心职责 | Agent 关键词 |
|----|------|----------|--------------|
| D-Execution | `organs/D-Execution/` | Agent 编排、工具调度 | "执行", "orchestration", "agent", "tool" |
| D-Economy | `organs/D-Economy/` | EU 账本、代谢、奖惩 | "经济", "能量", "EU", "代谢", "ledger" |
| D-Memory | `organs/D-Memory/` | 记忆存储、检索、演化 | "记忆", "memory", "存储", "检索" |
| D-Immunity | `organs/D-Immunity/` | 安全、威胁检测、防护 | "安全", "免疫", "security", "threat" |
| D-Logos | `organs/D-Logos/` | 文档管理、对齐、Agent 索引 | "文档", "logos", "文档对齐", "索引" |
| D-Gateway | `organs/D-Gateway/` | 外部接口、协议转换 | "网关", "gateway", "接口", "协议" |
| D-Genesis | `organs/D-Genesis/` | 系统创建、演化、初始化 | "创生", "genesis", "创建", "初始化" |
| D-Excretion | `organs/D-Excretion/` | 清理、归档、遗忘 | "排泄", "excretion", "清理", "归档" |

---

## 文件组织模式

### 标准 Organ 三层结构

每个功能域都遵循相同的三层结构：

```
D-{Domain}/
├── README.md              # 主文档（必选）
├── ARCHITECTURE.md        # 架构设计（推荐）
├── MEMBRANE.md            # 细胞膜协议（推荐）
├── rules/                 # 规则和协议
│   ├── R1-*.md           # L1 规则
│   ├── R2-*.md           # L2 规则
│   └── R3-*.md           # L3 规则
├── organs/                # 核心组件
│   ├── *.py              # Python 模块
│   └── __init__.py       # 模块导出
├── data/                  # 数据存储
│   ├── *.db              # SQLite 数据库
│   ├── *.json            # JSON 配置
│   └── *.yaml            # YAML 配置
├── prototypes/            # 原型（可选，如 D-Logos）
│   └── *.md              # 原型文档
└── tests/                 # 测试
    ├── unit/             # 单元测试
    └── integration/      # 集成测试
```

### Agent 查找路径提示

| 需求 | 推荐路径 | 示例 |
|------|----------|------|
| 查找 API | `organs/D-{Domain}/README.md` → "📚 API 文档" | `organs/D-Execution/README.md#L169` |
| 查找架构 | `organs/D-{Domain}/ARCHITECTURE.md` | `organs/D-Execution/ARCHITECTURE.md` |
| 查找规则 | `organs/D-{Domain}/rules/` | `organs/D-Execution/rules/symphony_protocol.md` |
| 查找代码 | `organs/D-{Domain}/organs/` | `organs/D-Execution/organs/agent_orchestrator.py` |
| 查找公理 | `nucleus/Z-Spore/dna/` | `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md` |

---

## 代码实体速查表

### 关键类

| 类名 | 位置 | 职责 |
|------|------|------|
| AgentOrchestrator | `organs/D-Execution/organs/agent_orchestrator.py` | Agent 生命周期管理 |
| ToolDispatcher | `organs/D-Execution/organs/tool_dispatcher.py` | 工具调度 |
| ExecutionCoordinator | `organs/D-Execution/organs/execution_coordinator.py` | 执行协调 |
| URIRouter | `nucleus/Z-Microkernel/organs/uri_router.py` | BOS-URI 路由 |
| EnergyLedger | `organs/D-Economy/organs/energy_ledger.py` | EU 账本 |
| RewardEngine | `organs/D-Economy/organs/reward_engine.py` | 奖惩引擎 |
| BaseMembrane | `nucleus/Z-Microkernel/organs/base_membrane.py` | 细胞膜基类 |
| DocStatementExtractor | `organs/D-Logos/organs/doc_extractor.py` | 文档声明提取 |
| ImplementationScanner | `organs/D-Logos/organs/impl_scanner.py` | 代码实现扫描 |
| DiffAnalyzer | `organs/D-Logos/organs/diff_analyzer.py` | 差异分析 |

### 关键函数

| 函数 | 位置 | 说明 |
|------|------|------|
| Orchestrator.start_agent() | `agent_orchestrator.py` | 启动 Agent |
| Dispatcher.call() | `tool_dispatcher.py` | 调用工具 |
| Coordinator.call() | `execution_coordinator.py` | 通过 URI 调用 |
| Router.resolve() | `uri_router.py` | 解析 URI |
| ledger.deduct_eu() | `energy_ledger.py` | 扣税 |
| reward.process_experience() | `reward_engine.py` | 处理经验 |

---

## Agent 使用示例

### 示例 1: 查找 Agent 编排代码

```python
# Agent 需求："我想了解如何启动 Agent"

# 步骤 1: 查找 D-Execution
# 路径: organs/D-Execution/README.md

# 步骤 2: 查找 API 文档
# 查找: "## 📚 API 文档" → "### AgentOrchestrator"

# 步骤 3: 查找代码
# 路径: organs/D-Execution/organs/agent_orchestrator.py

# 结果:
class AgentOrchestrator:
    def start_agent(agent_id: str) -> str
        """启动指定的 Agent"""
```

### 示例 2: 查找 BOS-URI 规范

```python
# Agent 需求："BOS-URI 格式是什么？"

# 步骤 1: 查找 D-Execution README
# 路径: organs/D-Execution/README.md

# 步骤 2: 查找 "## 🎯 BOS-URI 规范"

# 结果:
bos://{domain}/{resource}/{action}
```

---

## 最后更新

- **版本**: 1.0.0
- **更新时间**: 2026-03-05
- **下次刷新**: 2026-03-05 + 3600 秒

---

**[Generated by AgentIndexProvider]**
