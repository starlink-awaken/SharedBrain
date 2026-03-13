---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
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



# 文档体系化建设：问题诊断与解决方案

> **项目状态**: 诊断阶段
> **创建日期**: 2026-03-04
> **类型**: 文档架构演进项目
> **优先级**: P0

---

## 一、问题诊断

### 1.1 当前文档体系现状

#### 1.1.1 文档规模统计

```
根目录文档:
- SOUL.md (358行) - 数字生命宪法
- README.md (106行) - 系统概览
- AGENTS.md (551行) - AI智能体生存指南

docs/ 目录结构:
├── 00-overview/     (4文件)
├── 10-strategy/    (5文件)
├── 20-architecture/ (30+文件)
├── 25-implementation/ (50+文件)
├── 30-user-guides/  (2文件)
├── 40-operations/  (6文件)
├── 50-reference/    (30+文件)
└── 90-internal/   (15+文件)

总计: 150+ 文档文件
```

#### 1.1.2 文档质量矩阵

| 维度 | 现状 | 评分 (1-5) |
|------|------|------------|
| 完整性 | 覆盖主要领域但深度不一 | 3 |
| 一致性 | 命名/格式/结构不统一 | 2 |
| 可维护性 | 无统一管理机制 | 1 |
| 可发现性 | 缺乏索引和导航 | 2 |
| AI友好性 | 元数据过重但缺乏语义 | 2 |
| 时效性 | 部分文档过期 | 2 |

---

### 1.2 问题一：架构失配

#### 1.2.1 症状描述

系统采用"微内核分形架构"，但文档是"平面散落式"。

```
系统架构:
nucleus/Z-Spore/     → 生命种子 (DNA + 原型)
nucleus/Z-Core/      → 绝对集权 (公理 + 法律)
nucleus/Z-Microkernel/ → 神经微内核
organs/D-Execution/  → 功能域

文档架构:
docs/
├── 00-overview/    → 无对应
├── 10-strategy/    → 部分对应 L1-Intent
├── 20-architecture/→ 部分对应 Z-Core
├── 25-implementation/ → 散打
├── 40-operations/  → 无对应
└── ...
```

#### 1.2.2 根本原因

1. **设计时序缺失**: 先有代码架构，后补文档，无统一规划
2. **映射关系缺失**: 文档层与系统层无对应规则
3. **演化机制缺失**: 系统在演进，文档未同步

#### 1.2.3 影响评估

| 影响项 | 严重程度 | 描述 |
|--------|----------|------|
| AI理解成本 | 高 | AI 无法建立"文档→系统"的映射 |
| 信息冗余 | 中 | 相同概念多处重复 |
| 维护困难 | 高 | 改一处不知是否需改多处 |

---

### 1.3 问题二：缺乏治理

#### 1.3.1 症状描述

系统有完整的治理层级（L0-Genome → L1-Intent → L2-Law），但文档无治理。

```
系统治理:
nucleus/Z-Spore/dna/       → 公理层 (不可改)
nucleus/Z-Core/L1-Intent/  → 意图层 (愿景)
nucleus/Z-Core/L2-Law/     → 法律层 (规则)

文档治理:
docs/  → 无层级，谁都可以创建/修改
```

#### 1.3.2 具体表现

1. **入口无过滤**
   - 任何人都可以创建文档
   - 无法区分"官方认证"vs"个人笔记"
   - AI 可能读到过时或错误信息

2. **状态不可知**
   - YAML 有 Status 字段但无统一规则
   - ACTIVE / DEPRECATED / EXPERIMENTAL 混用
   - 无法判断文档是否"可信赖"

3. **引用无版本**
   - 链接指向可能已废弃的内容
   - 旧路径 vs 新路径混杂
   - 20260302 时代的文档可能仍存在

#### 1.3.3 根本原因

- 未将"文档治理"视为系统级能力
- 缺少文档领域的"免疫系统"
- 无"文档宪法"定义规则

---

### 1.4 问题三：无生命周期

#### 1.4.1 症状描述

文档从创建到消亡无任何管理机制。

```
文档现状:
├── 2025-07-16-council-refactor-action-plan.md  (2025年，已过时)
├── 20260302-architecture-evolution/            (2026-03-02，可能仍有效)
├── 20260303-*                                  (2026-03-03，最新)
└── active/ vs completed/ 区分模糊
```

#### 1.4.2 生命周期各阶段问题

| 阶段 | 问题 |
|------|------|
| **摄入** | 无"文档提案"流程，谁都能创建 |
| **诞生** | 格式/命名不规范，YAML 头不一致 |
| **成长** | 分散各处，无关联引用 |
| **成熟** | 不知是否为"权威版本" |
| **衰老** | 不知何时过期，无提醒 |
| **死亡** | 可能仍被引用，无404机制 |

#### 1.4.3 熵增终局预测

```
当前状态: 150+ 文档
每年增长: ~50 文档 (估算)
5年后: ~400 文档

熵增曲线:
 Year 0: ██░░░░░░░░ 150 docs (可维护)
 Year 1: ████░░░░░░ 200 docs (开始吃力)
 Year 2: █████░░░░░ 250 docs (需要整理)
 Year 3: ██████░░░░ 300 docs (信息噪声)
 Year 5: ██████████ 400+ docs (难以使用)
```

---

### 1.5 问题四：AI 不友好

#### 1.5.1 信息获取效率分析

| 场景 | 理想路径 | 实际路径 | 效率损失 |
|------|----------|----------|----------|
| 新 AI 加入 | 读入口文档 → 了解全貌 | 遍历 150+ 文档 | 90% |
| 理解系统架构 | 读系统文档 | SOUL+README+AGENTS+20-arch | 75% |
| 查找 API | 读 API 目录 | 散落 60-api/, technical/, deep-dive/ | 60% |
| 追踪变更 | 读变更日志 | 翻 docs/25-implementation/ | 80% |

#### 1.5.2 具体痛点

1. **元数据过重**
   ```yaml
   ---
   Type: Knowledge
   Status: ACTIVE
   Version: X.Y.Z
   Owner: '@Persona'
   Layer: L0-L4
   Constraint: "[!!]"
   Membrane: ...
   ---
   ```
   每个文件 10+ 行 YAML，AI 需要解析大量噪声

2. **无语义索引**
   - 文档间无"血缘"追踪
   - 无法知道"A 文档依赖 B 文档"
   - 改一处不知影响范围

3. **入口模糊**
   - 根目录有 3 个入口 (SOUL, README, AGENTS)
   - 各有侧重，AI 难以判断优先级
   - docs/00-overview/ 实际非"第一入口"

---

## 二、解决方案设计

### 2.1 核心理念：文档即系统

> 借鉴系统架构思路，将文档视为一个"文档生命体"

```
传统思维: 文档是"附属物"，代码的说明
新思维:   文档是"子系统"，有架构/治理/演化
```

类比映射：

| 系统组件 | 文档对应 | 职责 |
|---------|---------|------|
| D-Execution | Doc-Execution | 文档的创建/修改/执行 |
| D-Memory | Doc-Memory | 文档版本/关联/检索 |
| D-Immunity | Doc-Immunity | 质量/过期/清理 |
| D-Genesis | Doc-Genesis | 模板/生成/演进 |
| Z-Spore/dna | Doc-Genome | 文档公理/元规则 |
| BaseMembrane | Doc-Membrane | 文档隔离/权限 |

---

### 2.2 解决方案一：建立文档宪法

#### 2.2.1 文档宪法结构

```yaml
# docs/SOUL.md (新建)
---
Type: Constitution
Status: ACTIVE
Authority: SELF
Layer: DOC_L0
---

# 文档宪法

## 形式化摘要
```
DOC_SYSTEM ≡ Constitution ∧ Manifesto ∧ Protocol
公理 ≝
  (D1) ∀doc: has_metadata(doc) ∧ valid_schema(doc)
  (D2) ∀ref: versioned(ref) ∨ rejected(ref)
  (D3) lifecycle(doc) ∈ {BORN, ACTIVE, DEPRECATED, ARCHIVED}
  (D4) ∀change: audited(change) ∧ traced(change)
```

## 核心原则
1. **唯一真相源**: 每个知识点只存在于一个权威位置
2. **版本契约**: 所有引用必须带版本或状态
3. **代谢法则**: 文档有生命周期，过期必须归档
4. **AI 可读**: 机器可解析，人可理解
```

#### 2.2.2 文档法律层

```yaml
# docs/nucleus/Doc-Genome/rules/
├── D0-DOC-AXIOM.md        # 文档公理
├── D1-DOC-NAMING.md       # 命名规范
├── D2-DOC-METADATA.md    # 元数据规范
├── D3-DOC-LIFECYCLE.md   # 生命周期规范
└── D4-DOC-GOVERNANCE.md  # 治理规范
```

---

### 2.3 解决方案二：创建文档微内核

#### 2.3.1 架构设计

```
docs/
├── nucleus/                    # 文档核心层
│   └── Doc-Genome/            # 文档公理 + 模板
│       ├── rules/             # 文档法律
│       └── templates/         # 文档模板
├── D-Doc_Execution/           # 文档执行域
│   ├── workflows/             # 创建/修改工作流
│   └── validators/            # 格式/命名验证
├── D-Doc_Memory/              # 文档记忆域
│   ├── index.json             # 全局索引
│   ├── lineage/               # 文档血缘图
│   └── search/                # 语义索引
├── D-Doc_Immunity/            # 文档免疫域
│   ├── quality/               # 质量检查
│   ├── deprecation/           # 过期警告
│   └── cleanup/               # 清理规则
├── D-Doc_Genesis/             # 文档进化域
│   ├── templates/             # 模板生成
│   └── automation/            # 自动化工具
└── 00-README.md               # 唯一入口
```

#### 2.3.2 核心组件

**1. Doc-Genome (文档基因)**
- 定义文档"出生"规则
- 模板库管理
- 元数据 Schema

**2. Doc-Execution (文档执行)**
- 文档创建工作流
- 修改审批流程
- 状态变更管理

**3. Doc-Memory (文档记忆)**
- 全局索引 (index.json)
- 血缘追踪 (lineage graph)
- 双向链接

**4. Doc-Immunity (文档免疫)**
- 质量扫描 (链接检查、格式验证)
- 过期预警 (根据 last_updated)
- 自动归档

**5. Doc-Genesis (文档进化)**
- 模板生成
- 批量迁移
- 文档重构

---

### 2.4 解决方案三：建立生命周期

#### 2.4.1 文档状态机

```
        ┌─────────────────────────────────────┐
        │                                     │
        ▼                                     │
    ┌───────┐    create    ┌────────┐       │
    │ DRAFT │ ──────────▶  │ REVIEW │       │
    └───────┘              └────┬───┘       │
                               │ approve    │
                        ┌──────▼──────┐     │
                        │   ACTIVE    │ ◀───┘
                        └──────┬──────┘
                               │ deprecate
                        ┌──────▼──────┐
                        │ DEPRECATED  │
                        └──────┬──────┘
                               │ archive
                        ┌──────▼──────┐
                        │  ARCHIVED   │
                        └─────────────┘
```

#### 2.4.2 生命周期规则

| 状态 | 存活周期 | AI 可读 | 链接可达 | 需操作 |
|------|----------|---------|----------|--------|
| DRAFT | 7天 | 否 | 否 | 完稿 |
| REVIEW | 3天 | 否 | 否 | 审批 |
| ACTIVE | 180天 | 是 | 是 | 维护 |
| DEPRECATED | 90天 | 是 | 警告 | 迁移 |
| ARCHIVED | 永久 | 有限 | 否 | 保留 |

---

### 2.5 解决方案四：AI 友好入口

#### 2.5.1 一级入口 (START_HERE.md)

```markdown
# SharedBrain 文档中心

> AI 智能体入门指南 | 版本: 2026.03

## 快速导航

| 你需要什么 | 推荐文档 | 预计时间 |
|-----------|----------|----------|
| 了解系统是什么 | [01-系统概览](#) | 3分钟 |
| 让 AI 启动系统 | [02-快速开始](#) | 5分钟 |
| 理解架构设计 | [10-架构文档](#) | 15分钟 |
| 查找 API 参考 | [50-API索引](#) | 2分钟 |
| 了解当前项目 | [25-实施追踪](#) | 5分钟 |

## 系统映射

- **代码**: `nucleus/` + `organs/`
- **文档**: `docs/`
- **入口**: 本文档

## 文档状态

![文档健康度](link/to/dashboard)
- 总文档: 150+
- 活跃: 120
- 待清理: 30

[查看完整索引 →](index.json)
```

#### 2.5.2 二级索引 (index.json)

```json
{
  "version": "2026.03",
  "generated": "2026-03-04T00:00:00Z",
  "stats": {
    "total": 156,
    "active": 124,
    "deprecated": 22,
    "archived": 10
  },
  "categories": [
    {
      "name": "核心概念",
      "path": "docs/00-overview/",
      "entry": "README.md",
      "ai_priority": 1
    },
    {
      "name": "系统架构",
      "path": "docs/20-architecture/",
      "entry": "20-system-architecture.md",
      "ai_priority": 2
    }
  ],
  "lineage": {
    "SOUL.md": ["README.md", "AGENTS.md"],
    "README.md": ["docs/00-overview/README.md"]
  }
}
```

---

## 三、实施路径

### 3.1 阶段划分

#### Phase 0: 诊断 (1周)
- [x] 问题分析 (本文档)
- [ ] 方案评审
- [ ] 优先级确认

#### Phase 1: 基础建设 (2周)
- [ ] 创建 docs/SOUL.md (文档宪法)
- [ ] 建立 docs/nucleus/ 目录结构
- [ ] 定义文档元数据 Schema
- [ ] 创建 START_HERE.md

#### Phase 2: 索引系统 (2周)
- [ ] 编写索引生成脚本
- [ ] 建立文档血缘追踪
- [ ] 创建 AI 友好入口

#### Phase 3: 免疫系统 (2周)
- [ ] 实现文档质量扫描
- [ ] 建立过期预警机制
- [ ] 制定清理规则

#### Phase 4: 自动化 (持续)
- [ ] 文档创建模板
- [ ] 自动化验证
- [ ] 定期审计

### 3.2 资源估算

| 阶段 | 工作量 | 依赖 |
|------|--------|------|
| Phase 1 | 2人日 | 无 |
| Phase 2 | 3人日 | Phase 1 |
| Phase 3 | 3人日 | Phase 2 |
| Phase 4 | 持续 | 全 |

---

## 四、风险与对策

### 4.1 风险

| 风险 | 影响 | 对策 |
|------|------|------|
| 文档惯性 | 团队不遵守新规范 | 渐进式 + 自动化约束 |
| 维护成本 | 体系建设本身需维护 | 最小化 + 自动化 |
| 与代码脱节 | 文档与代码不同步 | 建立代码即文档机制 |

### 4.2 成功标准

- [ ] 新 AI 能在 5 分钟内理解系统
- [ ] 文档变更可追踪
- [ ] 过期文档自动预警
- [ ] 单一入口可到达任意知识

---

## 五、附录

### 5.1 术语定义

| 术语 | 定义 |
|------|------|
| 文档宪法 | 文档领域的最高规则集 |
| 文档基因 | 定义文档结构和模板的元规则 |
| 文档血缘 | 文档间的引用关系图 |
| 文档免疫 | 质量检查和清理机制 |

### 5.2 参考资料

- 系统宪法: `SOUL.md`
- 文档标准: `docs/50-reference/standards/01-naming-convention.md`
- 实施追踪: `docs/25-implementation/`

---

**维护者**: 文档架构团队
**评审周期**: 每周
**版本**: 0.1 (Draft)
