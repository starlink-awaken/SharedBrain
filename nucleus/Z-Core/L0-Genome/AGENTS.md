---
Type: LeafNavigator
Layer: L0
Domain: nucleus
Module: Z-Core/L0-Genome
Status: ACTIVE
Updated: 2026-03-07
Authority: 4
Compiled-From: []
Keywords: [axiom, constitution, genome, immutable, readonly, RFC, R0-ACT-SYS, Authority-4]
---

# nucleus/Z-Core/L0-Genome — 基因组（宪法公理层）

> **L3 叶节点 · 只读宪法层**：存放系统最高层公理、本体论、伦理准则。
> ⚠️ **Authority = 4（最高）**：此层文件的修改需要系统级 RFC 审批，不可随意编辑。

---

## ⚡ 快查

- 查阅第一公理 → `R0-ACT-SYS-AX01-01_prime_axiom.md`
- 查阅命名规范 → `R0-ACT-SYS-ST01-07_naming_convention.md`
- 查阅架构标准 → `R0-ACT-SYS-ST01-01_architecture_standard.md`
- ⛔ 此层文件不可直接修改，必须走 RFC 流程（见 `L2-Law/rfc_pipeline.py`）

## 🗺️ 位置与职责

```
SharedBrain/
└── nucleus/Z-Core/              ← L2 模块根
    └── L0-Genome/               ← 你在这里（宪法公理层）
        ├── .readonly            ← 只读标记文件（存在即触发保护）
        └── R0-ACT-SYS-*.md     ← 公理/标准/协议文档（24个）
```

**职责**：系统最高层的不可变公理（Axiom）、本体论（Ontology）、伦理（Ethics）、架构标准（Standard）、协议（Protocol）。这些文件是整个系统的「基因」，变更会影响所有下游行为。

---

## 📁 路由表

### 文件命名规则（严格格式）

所有文件必须遵循此命名模式：

```
R{层级}-{权限}-{范围}-{分类编号}-{版本}_{描述}.md

示例：
R0-ACT-SYS-AX01-01_prime_axiom.md

字段含义：
  R0        = 第0层（宪法层）
  ACT       = 权限（ACT=行动权, READ=只读, SYS=系统级）
  SYS       = 范围（SYS=全局系统）
  AX01      = 分类（AX=公理Axiom, GN=创世Genesis, LG=逻辑Logic,
               ON=本体Ontology, PH=哲学Philosophy, PT=协议Protocol,
               ST=标准Standard）
  01        = 序列号
  _描述     = snake_case 描述
```

### 现有文件按分类

| 分类前缀 | 含义 | 文件数 | 描述 |
|----------|------|--------|------|
| `AX01` | 公理（Axiom） | 13 | 核心系统公理（01-17，含缺号）|
| `GN01` | 创世（Genesis） | 3 | 分化协议、创世、噬菌体协议 |
| `LG01` | 逻辑（Logic） | 1 | 元规则 |
| `ON01` | 本体（Ontology） | 1 | 存在本体论 |
| `PH01` | 哲学（Philosophy） | 2 | 世界观、伦理 |
| `PT01` | 协议（Protocol） | 1 | 变异协议 |
| `ST01` | 标准（Standard） | 5 | 架构/膜/LLM接口/原型/命名规范 |

### 关键文件快速索引

| 文件 | 用途 |
|------|------|
| `R0-ACT-SYS-AX01-01_prime_axiom.md` | **第一公理**：系统存在的根本原则 |
| `R0-ACT-SYS-ST01-07_naming_convention.md` | **命名规范**：所有代码命名的权威来源 |
| `R0-ACT-SYS-ST01-01_architecture_standard.md` | **架构标准**：模块设计约束 |
| `R0-ACT-SYS-PH01-01_worldview.md` | **世界观**：系统设计哲学 |
| `R0-ACT-SYS-PH01-03_ethics.md` | **伦理准则**：AI 行为边界 |
| `R0-ACT-SYS-PT01-mutation_protocol.md` | **变异协议**：此层文件的合法修改流程 |

---

## ✍️ 操作规范

### 🔒 写入约束（Authority=4，最严格）

```
⛔ 禁止直接修改此目录中的任何 .md 文件
⛔ 禁止删除任何文件
⛔ 禁止新增未经审批的文件
```

### ✅ 合法修改流程（RFC 流程）

1. 在 `nucleus/Z-Core/L2-Law/` 创建 RFC 草稿
2. 通过 `rfc_pipeline.py` 进行治理审查
3. RFC 通过后，才可修改 L0-Genome 中对应文件
4. 修改完成后更新 `R0-ACT-SYS-PT01-mutation_protocol.md` 的变更记录

### 新增文件规则

若 RFC 批准新增公理/标准：
1. 命名必须严格遵循 `R0-ACT-SYS-{分类}{序号}-{版本}_{描述}.md` 格式
2. 序列号不可复用（缺号不影响，禁止填补已删除的序号）
3. 新文件首行必须包含：`# {分类全称}：{标题}`

### `.readonly` 文件

此目录包含 `.readonly` 标记文件。自动化工具（D-Logos 流水线、governance-check.py）在检测到此标记时会：
- 拒绝直接写入操作
- 要求走 RFC 流程
- 在审计日志中记录访问尝试

---

## 🔗 依赖关系

### 此模块依赖

```
无外部依赖（此层是依赖树根节点）
```

### 被以下层依赖（只读引用）

```
nucleus/Z-Core/L1-Intent/    # 读取公理推导意图规则
nucleus/Z-Core/L2-Law/       # 读取公理编写治理法规
所有 organs/D-*/             # 遵守公理约束
```

---

## ✅ 验证与测试

```bash
# 检查文件命名合规性
ls nucleus/Z-Core/L0-Genome/ | grep -v '^R0-ACT-SYS-' | grep '\.md$'
# 期望：空输出（所有 .md 文件都符合命名规则）

# 检查是否有非 .md 文件（除 .readonly 和 __*）
ls nucleus/Z-Core/L0-Genome/ | grep -v '\.md$' | grep -v '^\.readonly$' | grep -v '^__'
# 期望：空输出

# governance 合规检查
python3 10-support/01-scripts/governance_check.py nucleus/Z-Core/L0-Genome/

# 验证 AGENTS.md 本身
python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/L0-Genome/AGENTS.md
```

---

## 📚 文档位置

| 类型 | 位置 |
|------|------|
| 变更历史 | `R0-ACT-SYS-PT01-mutation_protocol.md` 内的变更记录 |
| RFC 草稿 | `nucleus/Z-Core/L2-Law/` |
| 架构讨论 | `docs/90-internal/` (ADR 格式) |

---

## 🔄 如何更新本文件

RFC 批准的新公理文件 → 在**关键文件快速索引**中补充；更新 `Updated:` 字段。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/L0-Genome/AGENTS.md`
