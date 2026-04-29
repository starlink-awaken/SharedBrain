---
Type: Prototype
Status: ACTIVE
Version: 1.0.0
Layer: D-Logos
Prototype: MetaDoc
Purpose: 自举文档 - Agent 通过本文档理解文档体系本身
Tags:
- agent-index
- meta-doc
- bootstrap
- self-description
Authority: organs/D-Logos/AGENTS.md
---

# MetaDoc - 元文档原型

**版本**: 1.0.0
**用途**: Agent 自举 - 通过本文档理解文档体系本身
**更新频率**: 随文档体系演化而更新

---

## 访问方式

### BOS-URI

```
bos://logos/index/meta
```

### Python API

```python
from organs.D_Logos.agent_index_provider import AgentIndexProvider

index = AgentIndexProvider()
meta = index.get_meta_doc()
```

---

## 🤖 Agent，你好！这是你的自举指南

如果你是一个 AI Agent，第一次接触 SharedBrain 项目，**本文档是专门为你准备的**。

通过阅读本文档，你将理解：
1. ✅ 项目的文档体系是如何组织的
2. ✅ 如何快速找到你需要的信息
3. ✅ 文档和代码是如何保持对齐的
4. ✅ 你如何参与文档的演化

---

## 📋 文档体系的自描述

### 文档体系架构图

```
SharedBrain 文档体系 (Documentation Genome)
│
├── 【位置 1】根级文档
│   ├── docs/archive/root_cleanup_20260428/SOUL.md                    # 数字生命宪法（必读）
│   ├── README.md                  # 系统入口（必读）
│   └── CLAUDE.md                  # AI 编程规范（必读，如果你是 AI）
│
├── 【位置 2】细胞核文档
│   └── nucleus/Z-Spore/dna/       # 基因组（公理文档）
│       ├── R0-ACT-SYS-AX01-*.md  # L0 公理（最高级）
│       └── ...
│
├── 【位置 3】功能域文档（同构映射）
│   └── organs/D-{Domain}/         # 每个域都有自己的文档
│       ├── README.md              # 主文档（必读）
│       ├── ARCHITECTURE.md        # 架构设计
│       ├── MEMBRANE.md            # 细胞膜协议
│       ├── rules/                 # 规则和协议
│       ├── organs/                # 代码（同构位置）
│       └── tests/                 # 测试
│
├── 【位置 4】历史文档（向后兼容）
│   └── docs/                      # 旧的 docs/ 目录
│       ├── 00-overview/           # 项目概览
│       ├── 20-architecture/       # 系统架构
│       └── tools/                # 文档对齐工具（已迁移到 D-Logos）
│
└── 【位置 5】Agent 索引（你在这里）
    └── organs/D-Logos/prototypes/  # 8 个核心原型
        ├── CodeStructure.md       # ← 代码结构
        ├── APIReference.md        # ← API 参考
        ├── ConfigRef.md           # ← 配置参考
        ├── ErrorCodes.md          # ← 错误码
        ├── QuickStart.md          # ← 快速开始
        ├── TaskRecipes.md         # ← 任务食谱
        ├── ChangeLog.md           # ← 变更日志
        └── MetaDoc.md             # ← 本文档！
```

### 关键洞察：同构映射

**文档架构与代码架构是同构的！**

这意味着：

| 如果你要找... | 文档位置 | 代码位置 |
|-------------|----------|----------|
| D-Execution 的文档 | `organs/D-Execution/README.md` | `organs/D-Execution/organs/` |
| D-Economy 的文档 | `organs/D-Economy/README.md` | `organs/D-Economy/organs/` |
| D-Logos 的文档 | `organs/D-Logos/README.md` | `organs/D-Logos/organs/` |

**为什么这很重要？**
- ✅ 你可以通过代码位置推断文档位置
- ✅ 你可以通过文档位置推断代码位置
- ✅ 对齐验证可以按目录级进行
- ✅ 这符合"微内核分形架构公理"

---

## 🔍 Agent 信息获取策略

### 策略 1: 需求 → 原型 → 文档/代码

当你有一个信息需求时：

```
Agent 需求
    │
    ▼
"我需要什么类型的信息？"
    │
    ├─ 代码结构 → CodeStructure.md
    ├─ API 详情 → APIReference.md
    ├─ 配置 → ConfigRef.md
    ├─ 错误 → ErrorCodes.md
    ├─ 快速上手 → QuickStart.md
    ├─ 任务做法 → TaskRecipes.md
    ├─ 变更历史 → ChangeLog.md
    └─ 理解体系 → MetaDoc.md（本文档）
    │
    ▼
找到具体位置
    │
    ▼
读取文档或代码
```

### 策略 2: 三层阅读法

对于任何组件，建议按三层阅读：

```
第一层：README.md
  ↓ (理解"是什么"和"怎么用")
第二层：ARCHITECTURE.md
  ↓ (理解"为什么这样设计")
第三层：MEMBRANE.md
  ↓ (理解"约束和接口")
第四层：代码（可选）
  ↓ (理解"具体实现")
```

**示例**: 理解 D-Execution

1. 读 `organs/D-Execution/README.md` - 了解功能和 API
2. 读 `organs/D-Execution/ARCHITECTURE.md` - 了解架构设计
3. 读 `organs/D-Execution/MEMBRANE.md` - 了解约束（如果存在）
4. 看 `organs/D-Execution/organs/` - 看具体代码（可选）

---

## 🔧 文档-代码对齐工具链

### 你应该知道的工具

作为 Agent，你可以使用这些工具来验证文档和代码的对齐：

| 工具 | 用途 | 命令 |
|------|------|------|
| **DocStatementExtractor** | 从 Markdown 提取架构声明 | `scan --docs docs` |
| **ImplementationScanner** | 扫描代码生成实现清单 | `scan --code .` |
| **DiffAnalyzer** | 比对文档和代码差异 | `diff` |
| **CLI** | 统一入口 | `python -m docs.tools.cli` |

### 何时使用对齐工具

| 场景 | 你应该做什么 |
|------|-------------|
| 你刚接触项目 | 运行 `scan` → `diff` → `report` 了解对齐状态 |
| 你要修改代码 | 修改后运行 `verify` 确保没有破坏对齐 |
| 你要修改文档 | 修改后运行 `scan` 验证文档声明提取 |
| 对齐率 < 90% | 查看差异报告，优先修复 Type B 差异 |

### 示例：运行对齐扫描

```bash
# 步骤 1: 扫描文档和代码
python -m docs.tools.cli scan --docs docs --code .

# 输出:
# 📄 扫描文档目录：docs
# ✅ 扫描完成：42 个文档
# 🔍 扫描代码目录：.
#   找到 156 个 Python 文件
# ✅ 扫描完成:
#   模块：156
#   类：89
#   函数：234
#   方法：567

# 步骤 2: 分析差异
python -m docs.tools.cli diff

# 输出:
# 🔍 分析文档 - 实现差异...
# ✅ 分析完成:
#   文档声明：300
#   代码实体：770
#   已匹配：270
#   未匹配文档：30
#   差异分布：A=10, B=15, C=3, D=2

# 步骤 3: 生成报告
python -m docs.tools.cli report --input diff-report.json --format markdown

# 输出:
# ✅ 报告已生成：diff-report.md
```

---

## 📚 8 个核心原型索引

### 原型清单

| 原型 | 用途 | Agent 什么时候用？ |
|------|------|-------------------|
| **CodeStructure** | 代码结构和文件组织 | "这个项目的代码是怎么组织的？" |
| **APIReference** | API 接口和调用模式 | "这个类/函数的签名是什么？" |
| **ConfigRef** | 配置文件位置和格式 | "配置文件在哪里？格式是什么？" |
| **ErrorCodes** | 错误码和日志位置 | "这个错误是什么意思？日志在哪里？" |
| **QuickStart** | 快速开始卡片 | "我是新来的，5 分钟上手" |
| **TaskRecipes** | 常见任务食谱 | "怎么做 X 这件事？" |
| **ChangeLog** | 变更日志 | "最近有什么变化？" |
| **MetaDoc** | 元文档（本文档） | "文档体系本身是怎么回事？" |

### 如何使用原型

**方式 1: BOS-URI**

```
bos://logos/index/{prototype_name}

示例:
bos://logos/index/code_structure
bos://logos/index/api?name=AgentOrchestrator
bos://logos/index/config
bos://logos/index/meta
```

**方式 2: Python API**

```python
from organs.D_Logos.agent_index_provider import AgentIndexProvider

index = AgentIndexProvider()

# 获取代码结构
structure = index.get_code_structure()

# 获取 API 参考
api = index.get_api_reference("AgentOrchestrator")

# 获取配置参考
config = index.get_config_ref()

# 获取元文档（本文档）
meta = index.get_meta_doc()
```

**方式 3: 直接读取文件**

```
路径: organs/D-Logos/prototypes/{PrototypeName}.md

示例:
organs/D-Logos/prototypes/CodeStructure.md
organs/D-Logos/prototypes/QuickStart.md
organs/D-Logos/prototypes/MetaDoc.md  # 本文档
```

---

## 🔄 文档体系的自演化

### 文档是如何更新的？

文档体系不是静态的，它会随代码一起演化：

```
代码变更
    │
    ▼
触发对齐检查
    │
    ├─ 对齐率 ≥ 90% → ✅ 继续
    └─ 对齐率 < 90% → ⚠️  需要更新文档
        │
        ▼
    生成差异报告
        │
        ▼
    人工或自动更新文档
        │
        ▼
    刷新 Agent 索引原型
        │
        ▼
    文档体系演化完成 ✅
```

### Agent 如何参与？

作为 AI Agent，你可以：

1. **发现对齐问题** - 运行 `scan` → `diff` 发现差异
2. **建议文档更新** - 基于代码变更生成文档更新建议
3. **验证修复** - 文档更新后验证对齐率是否恢复
4. **更新原型** - 帮助更新 8 个核心原型（Phase 2+）

---

## ❓ Meta FAQ（关于本文档的 FAQ）

### Q: 为什么要有 MetaDoc？

**A**: 因为 Agent 需要理解文档体系本身，这就是"自举"（Bootstrap）—— 文档体系描述文档体系自己。

### Q: 我读完 MetaDoc 之后应该读什么？

**A**: 建议按这个顺序：
1. QuickStart.md - 5 分钟快速上手
2. CodeStructure.md - 理解代码组织
3. 然后根据你的需求读其他原型

### Q: 文档体系会变化吗？

**A**: 会的。文档体系随代码一起演化，但 8 个核心原型的架构会保持稳定。

### Q: 我发现文档有错误怎么办？

**A**:
1. 运行对齐扫描：`python -m docs.tools.cli scan`
2. 查看差异报告：`python -m docs.tools.cli diff`
3. 如果是 Type A/C 差异，建议更新文档
4. 如果是 Type B/D 差异，建议评估是否补充/修正实现

### Q: 我可以修改 MetaDoc 吗？

**A**: MetaDoc（本文档）是文档体系的自描述，修改需要谨慎。建议先在 D-Logos 中讨论，确保修改后的 MetaDoc 仍然能准确描述文档体系。

---

## 🎉 恭喜！你已经完成自举！

现在你应该理解：

- ✅ 文档体系是如何组织的
- ✅ 如何快速找到你需要的信息
- ✅ 文档和代码是如何保持对齐的
- ✅ 如何使用 8 个核心原型
- ✅ 文档体系是如何演化的

**下一步**: 根据你的具体需求，去读对应的原型文档吧！

---

## 最后更新

- **版本**: 1.0.0
- **更新时间**: 2026-03-05
- **本文档描述的文档体系版本**: 1.0.0

---

**[Generated by AgentIndexProvider]**
**[This is MetaDoc - it describes the documentation genome itself]**
