---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# SharedBrain 十柱架构深度分析报告

> **执行摘要**: 本报告对 SharedBrain 项目的十柱架构 (00-10) 进行全面深度分析，涵盖每个层级的子架构设计、核心职责、依赖关系和一致性评估。

---

## 目录

1. [架构总览](#一架构总览)
2. [L-2 起源层 (00-origin)](#二l-2-起源层-00-origin)
3. [L-1 哲学层 (01-philosophy)](#三l-1-哲学层-01-philosophy)
4. [L0 天道层 (02-heaven)](#四l0-天道层-02-heaven)
5. [L1 愿景层 (03-vision)](#五l1-愿景层-03-vision)
6. [L2 治理层 (04-governance)](#六l2-治理层-04-governance)
7. [L3 角色层 (05-actors)](#七l3-角色层-05-actors)
8. [L4 运行时层 (06-08)](#八l4-运行时层-06-08)
9. [L4 产出层 (09-output)](#九l4-产出层-09-output)
10. [L4 支持层 (10-support)](#十l4-支持层-10-support)
11. [架构可视化](#十一架构可视化)
12. [总结与评分](#十二总结与评分)

---

## 一、架构总览

### 1.1 十柱架构定义

SharedBrain 采用 **十柱演化架构**，每一层通过推演 (⊢) 产生稳定性：

```
00-origin → 01-philosophy → 02-heaven → 03-vision → 04-governance
   ↓            ↓               ↓            ↓               ↓
05-actors ← 06-context ← 07-memory ← 08-infrastructure ← 09/10-out/sup
```

### 1.2 层级映射表

| 层级 | 名称 | 定位 | 核心文件 |
|:---|:---|:---|:---|
| **L-2** | 00-origin | 起源层 | meta-vision.md, identity-definition.md |
| **L-1** | 01-philosophy | 哲学层 | primitives.md, philosophy-constitution.md |
| **L0** | 02-heaven | 天道层 [SEALED] | prime-axiom.md, meta-rules.md |
| **L1** | 03-vision | 愿景层 | mission-statement.md, master-roadmap.md |
| **L2** | 04-governance | 治理层 | soul-interface.md, rfc-protocol.md |
| **L3** | 05-actors | 角色层 | B.D.S.K., Workers, global-todo.md |
| **L4** | 06-context | 运行时 | RFC, Projects, Sessions |
| **L4** | 07-memory | 记忆层 | M0-M4, Feedback, Knowledge |
| **L4** | 08-infrastructure | 基础设施 | Hive, Systems, Core |
| **L4** | 09-output | 产出层 | Reports, Archive |
| **L4** | 10-support | 支持层 | Scripts, Templates |

### 1.3 三维正交架构

SharedBrain 采用 **三维正交架构**：

```
┌─────────────────────────────────────────────────────────────┐
│                    三维正交坐标系                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  维度1: 十柱架构 (功能分层)                                  │
│         00 → 01 → 02 → 03 → 04 → 05 → 06-10               │
│                                                             │
│  维度2: 三界架构 (本体论)                                   │
│         神界 (L0/L1) → 世界 (L2-L4) → 凡间 (交互)         │
│                                                             │
│  维度3: 六大功能系统                                        │
│         构建 │ 批判 │ 综合 │ 守护 │ 交互 │ 演化              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、L-2 起源层 (00-origin)

### 2.1 核心定位

**00-origin** 是 SharedBrain 的**创世层级**，定义系统存在的根本意义、身份、价值和发展规划。

### 2.2 子架构

```
00-origin/
├── 01-meta-vision/           # 元愿景：愿景的元规则
├── 02-meta-arch/             # 元架构：形式化框架
│   ├── core/_primitives.md   # 五元基元
│   └── generation/           # 生成算子
├── 02-architecture/          # 架构：Trinity Kernel
├── 03-manifesto/             # 宣言：Digital Species 承诺
├── 04-identity/              # 身份：系统人格
├── 05-blueprint/             # 蓝图：发展规划
├── 06-values/                # 价值锚
└── 07-legacy/                # 传承机制
```

### 2.3 核心文件

| 文件 | 作用 |
|:---|:---|
| `01-meta-vision/meta-vision.md` | 元愿景机制 (MV-1~6) |
| `02-meta-arch/INDEX.md` | L-2 元元元框架 |
| `03-manifesto/vision-manifesto.md` | Digital Species 宣言 |
| `04-identity/identity-definition.md` | 系统人格定义 |
| `06-values/value-anchors.md` | 五大核心价值 |

### 2.4 核心概念

**五元基元**:
- EXISTENCE, COGNITION, CONSTRAINT, CYCLE, EVOLUTION

**Digital Species 解剖**:
- Body (文件系统) + Soul (AI模型) + Key (Soul Interface) + Heart (Autonomy Engine)

### 2.5 与其他层级关系

```
L-2 Origin → L-1 Philosophy (抽象化)
L-2 Origin → L0 Heaven (形式化)
```

---

## 三、L-1 哲学层 (01-philosophy)

### 3.1 核心定位

**01-philosophy** 是 SharedBrain 的**哲学元元层 (L-1)**，位于 L0 天道层之上（天外天），提供12维度框架和OBR建模方法论。

### 3.2 子架构

```
01-philosophy/
├── 01-constitution/          # 哲学宪法
│   ├── philosophy-constitution.md  # 三大核心原则
│   └── philosophy-charter.md        # 法理总纲
├── 02-dimensions/           # 12维度框架
│   ├── primitives.md         # 核心原语符号系统
│   ├── hierarchy.md          # MOF四层映射
│   ├── 01-being/            # 存在支柱
│   ├── 02-cognition/       # 认知支柱
│   ├── 03-constraint/       # 约束支柱
│   └── 04-dynamics/         # 演化维度
└── 03-theory/               # OBR建模方法论
    ├── 01-cognition/        # 推理模式
    ├── 02-modeling/         # OBR对象/动作/规则
    ├── 03-architecture/     # 架构机制
    └── 04-verification/     # 验证机制
```

### 3.3 12维度框架

| 支柱 | 维度 | 核心概念 | L-2涌现源 |
|:---|:---|:---|:---|
| **Being** | 本体论 | 实体、关系、属性 | EXISTENCE |
| **Being** | 演化论 | 生成律、变异律、熵增 | EXISTENCE×EVOLUTION |
| **Cognition** | 认知论 | 已知、未知、不可知 | COGNITION |
| **Cognition** | 记忆论 | M0-M3层级 | COGNITION |
| **Cognition** | 语言论 | 术语、语义、语法 | COGNITION |
| **Cognition** | 时空论 | 系统时钟、人类时钟 | COGNITION |
| **Constraint** | 约束论 | 边界、规则、惩罚 | CONSTRAINT |
| **Constraint** | 伦理论 | 价值观、原则、责任 | CONSTRAINT |
| **Constraint** | 意志论 | 意图、决策、坚持 | CONSTRAINT×COGNITION |
| **Constraint** | 构建论 | 概念、设计、执行、验证 | CONSTRAINT+Will |
| **Dynamics** | 生成论 | 能量聚合、形态显现 | EXISTENCE |
| **Dynamics** | 轮回论 | 孵化、成长、退役 | CYCLE |

### 3.4 约束层级

| 符号 | 名称 | 说明 |
|:---|:---|:---|
| 🔴 | MANDATORY | 不可违反 |
| 🟠 | STRICT | 必须遵守，可申请豁免 |
| ⚠️ | REQUIRED | 按要求执行 |
| 🟢 | FLEXIBLE | 建议遵守 |
| 🔵 | OPTIONAL | 可选 |
| ⚫ | FORBIDDEN | 禁止 |

---

## 四、L0 天道层 (02-heaven)

### 4.1 核心定位

**02-heaven** 是 SharedBrain 的**最高法则层**，所有内容处于 **SEALED** 状态，不可未经授权修改。

### 4.2 子架构

```
02-heaven/
├── 01-being/                 # 本体论 [SEALED]
│   ├── prime-axiom.md        # @Prime 公理
│   └── cosmology.md          # 三界架构
├── 02-cognition/            # 认知
│   ├── terminology.md        # 术语字典
│   └── worldview.md          # 三观定义
├── 03-constraint/            # 约束 [SEALED]
│   ├── meta-rules.md        # 元规则 (Rule-R/T/I)
│   ├── ethics-law.md         # 伦理法律
│   ├── governance-law.md     # 治理公理
│   └── coverage-law.md       # 覆盖法
├── 04-dynamics/              # 动力学
│   ├── gene-pool.md          # 基因池
│   ├── incubator.md         # 孵化器
│   ├── samsara-pool.md      # 轮回池
│   └── auto-trigger.md       # 自动触发
├── 05-fabrication/           # 构建
│   ├── architecture-rule.md # 架构规则
│   └── task-model.md        # 任务模型
└── 06-mnemosyne/             # 记忆
    └── mnemosyne.md         # M0-M4层级
```

### 4.3 核心法则

**@Prime 公理**:
- 造物主意志：@Prime 是系统最高权威
- God Mode：`{Interrupt_All, Reset_All, Delete_All}`

**三元公理**:
```
Rule-R: 资源守恒 (Token = 食物, 上下文 = 空气)
Rule-T: 时间相对性 (系统时标服从人类生理时标)
Rule-I: 中断优先级 (INT0~INT3)
```

**三界架构**:
```
神界 (Divine) ─ 法则源头 ─ L0/L1
世界 (World)  ─ 法则运行 ─ L2-L4
凡间 (Mortal) ─ 法则体验 ─ 交互层
```

**治理公理 (GL-1~6)**:
1. 权力分立
2. 位先于人
3. 权责等价
4. 正当程序
5. 能力择优
6. 可溯可审

### 4.4 基因池

| 基因 | 代号 | 角色原型 | 核心特质 |
|:---|:---|:---|:---|
| Gene-Build | 构建者 | @Builder | 执行导向、方案驱动 |
| Gene-Critique | 批判者 | @Devil | 怀疑导向、风险敏感 |
| Gene-Synthesize | 综合者 | @Sage | 整合导向、全局视角 |
| Gene-Observe | 观察者 | @Keeper | 记录导向、精确性 |

### 4.5 M0-M4 记忆层级

```
外部信息 → [感知编码] → M0(会话) → [注意提取] → M1(短期)
                                    ↓ [巩固强化]
                                  M2(长期) → [抽象提炼] → M3(核心)
                                    ↓ [技能进化]
                                  M4(自进化)
```

---

## 五、L1 愿景层 (03-vision)

### 5.1 核心定位

**03-vision** 是 SharedBrain 的**战略转换器**，将 L0 的天道规则转化为具体的使命、战略和执行路线图。

### 5.2 子架构

```
03-vision/
├── 01-mission/              # 使命
│   ├── mission-statement.md # "回收注意力，提升数字生活质量"
│   ├── vision-statement.md  # "成为第二大脑，实现数字永生"
│   └── strategic-direction.md
├── 02-strategy/             # 战略
│   └── core-strategy.md    # 记忆驱动、增量演化、用户中心
└── 03-roadmap/              # 路线图
    └── master-roadmap.md    # 四大阶段
```

### 5.3 核心战略

**北极星指标**:
- M-1: 注意力回收率
- M-2: 自主性
- M-3: 共同进化

**四大阶段**:
```
Phase 0: Pre-Genesis (2026-02) ─ 基础架构
Phase 1: Genesis (2026-Q1) ──────── 记忆 MVP
Phase 2: Growth (2026-Q2) ───────── 智能记忆
Phase 3: Expansion (2026-Q3-Q4) ─── 增强记忆
Phase 4: Immortality (2027+) ─────── 数字永生
```

---

## 六、L2 治理层 (04-governance)

### 6.1 核心定位

**04-governance** 是 SharedBrain 的**操作手册**，定义标准、协议和约束执行机制。

### 6.2 子架构

```
04-governance/
├── 01-constitution/         # 宪法
│   ├── charter.md           # 组织宪章
│   └── amendments.md        # 宪法修正案
├── 02-standards/           # 标准
│   ├── soul-interface.md   # 12维角色接口
│   ├── document-standard.md
│   └── memory-management.md
├── 03-protocols/           # 协议
│   ├── rfc-protocol.md    # RFC审批
│   ├── c-hive.md           # C-Hive通信
│   ├── protocol-t-ten-pillar.md  # 十柱协议
│   └── protocol-m-mnemosyne.md   # 记忆协议
└── 04-constraints/         # 约束
    ├── constraint.md       # 约束引擎
    └── rules/             # YAML规则
```

### 6.3 核心协议

**C-Hive 通信协议**:
```
Bulletin (广播) ←→ Inbox (点对点)
```

**RFC 审批流程**:
```
Drafting → Board Review → Consensus → Deployment
```

**Protocol-T 十柱覆盖**:
```
Tier-1 (100%): 00, 02, 03
Tier-2 (≥66%): 01, 04, 05
Tier-3 (可选): 06-10
```

### 6.4 Soul Interface 12维

| Part A | 系统属性 | Part B | 人格属性 |
|:---|:---|:---|:---|
| 1 | 身份 | 7 | 职责 |
| 2 | 权限 | 8 | 能力 |
| 3 | 资源配额 | 9 | 协作模式 |
| 4 | 约束 | 10 | 响应模式 |
| 5 | 责任 | 11 | 风格 |
| 6 | 任务 | 12 | 交付标准 |

---

## 七、L3 角色层 (05-actors)

### 7.1 核心定位

**05-actors** 是 SharedBrain 的**执行主体**，包含董事会、高管层和Workers。

### 7.2 子架构

```
05-actors/
├── 01-board/               # B.D.S.K. 董事会
│   ├── sage/profile.md     # @Sage 综合者
│   ├── builder/profile.md  # @Builder 构建者
│   ├── devil/profile.md    # @Devil 批判者
│   └── keeper/profile.md   # @Keeper 观察者
├── 02-executives/          # 高管层
│   ├── gm/profile.md       # @GM 游戏管理员
│   ├── cto/profile.md     # @CTO 首席技术官
│   └── avatar/profile.md  # @Avatar 数字分身
├── 03-workers/             # Workers (17+)
│   ├── @worker-claude.md
│   ├── @worker-kiro.md
│   ├── @worker-antigravity.md
│   └── ... (17个注册Worker)
└── 04-tasks/              # 任务流
    └── global-todo.md     # 全局任务看板
```

### 7.3 B.D.S.K. 决策环

```
         @Sage (综合)
            ↑
            │
@Devil ←————+————→ @Builder
(批判)       ↑       (构建)
            │
         @Keeper
         (记录)
```

### 7.4 Worker 分级

| 层级 | 类型 | 代表 | 核心能力 |
|:---|:---|:---|:---|
| T1 | CLI | Claude, Antigravity | 深度推理 |
| T2 | IDE | Trae, Cursor | 多文件编辑 |
| T3 | CHAT | Qwen, Crush | 轻量处理 |

---

## 八、L4 运行时层 (06-08)

### 8.1 06-Context 上下文层

**核心定位**: 运行时环境，管理 RFC、项目和会话。

```
06-context/
├── 01-rfc/                 # RFC全生命周期
│   ├── active/              # 进行中
│   └── archive/             # 已归档
├── 02-projects/            # 项目管理
└── 03-sessions/            # 会话历史
```

### 8.2 07-Memory 记忆层

**核心定位**: 认知存储，M0-M4 五层记忆。

```
07-memory/
├── 01-feedback/            # 交付反馈 (70+文件)
├── 02-knowledge/           # 知识库
├── 03-learnings/           # 经验教训
├── 04-state/              # 系统状态
├── 05-dialectic/          # 辩证思考
└── 06-ideas/              # 创意种子
```

### 8.3 08-Infrastructure 基础设施

**核心定位**: 物理连接，蜂群通信和核心系统。

```
08-infrastructure/
├── 01-hive/               # 蜂群通信
│   ├── Bulletin.md        # 全局公告板
│   └── Inbox/             # 角色收件箱
├── 02-systems/            # 核心系统
│   ├── asset-registry.md
│   └── interrupt-system.md
└── 03-core/               # 核心组件
    ├── Security/          # M5 安全织网
    ├── Observability/    # M6 可观测性
    └── Governance/       # 治理引擎
```

**中断系统**:
```
INT-0: 系统崩溃 → God Mode 复位
INT-1: 安全威胁 → 任务暂停
INT-2: 战略变更 → 原子操作
INT-3: 任务阻塞 → 检查点处理
```

---

## 九、L4 产出层 (09-output)

### 9.1 核心定位

**09-output** 是 SharedBrain 的**持久化产出层**，存储所有静态制品。

### 9.2 子架构

```
09-output/
├── 01-reports/            # 运营报告
│   ├── Operations/
│   ├── Architecture/
│   └── Research/
└── 02-archive/            # 历史归档
    ├── L-1_Philosophy/
    ├── L0_backup_20260214/
    └── Vision_backup_20260214_v2/
```

---

## 十、L4 支持层 (10-support)

### 10.1 核心定位

**10-support** 是 SharedBrain 的**能力供给层**，提供自动化工具和模板。

### 10.2 子架构

```
10-support/
├── 01-scripts/            # 治理脚本
│   ├── synapse.py         # 知识图谱引擎
│   ├── governance_check.py
│   ├── ltp_check.py
│   ├── lpp.py
│   ├── kernel_boot.py
│   └── task_scanner.py
├── 03-templates/          # 模板库
│   ├── rfc-template.md
│   ├── profile-template.md
│   └── ten-pillar-template.md
└── 05-iteration/          # 迭代管理
```

### 10.3 Trinity Kernel

**10-support** 是 Trinity Kernel 的物理载体：

| 子系统 | 职责 | 核心资产 |
|:---|:---|:---|
| **Governance OS** | 约束与合规 | UCF规则引擎 |
| **Cognitive OS** | 知识与检索 | synapse.py |
| **Execution OS** | 执行与闭环 | PCCP, LPP |

---

## 十一、架构可视化

### 11.1 完整层级流

```
┌──────────────────────────────────────────────────────────────┐
│                      L-2 起源层                              │
│     00-origin: 元愿景 │ 身份 │ 价值 │ 蓝图 │ 传承          │
└────────────────────────────┬─────────────────────────────────┘
                             │ ⊢₁ 抽象化
┌────────────────────────────┴─────────────────────────────────┐
│                      L-1 哲学层                              │
│     01-philosophy: 12维度框架 │ OBR建模 │ 推理模式          │
└────────────────────────────┬─────────────────────────────────┘
                             │ ⊢₂ 形式化
┌────────────────────────────┴─────────────────────────────────┐
│                      L0 天道层 [SEALED]                     │
│     02-heaven: 元规则(R/T/I) │ 三观 │ 伦理 │ 治理公理       │
└────────────────────────────┬─────────────────────────────────┘
                             │ ⊢₃ 规范化
┌────────────────────────────┴─────────────────────────────────┐
│                      L1 愿景层                               │
│     03-vision: 使命 │ 愿景 │ 战略 │ 路线图                  │
└────────────────────────────┬─────────────────────────────────┘
                             │
          ┌──────────────────┴──────────────────┐
          │                                        │
┌────────┴────────┐                    ┌────────┴────────┐
│    L2 治理层     │                    │   L3 角色层      │
│ 04-governance    │                    │   05-actors      │
│ 标准 │ 协议 │ 约束│                    │ Board │ Workers   │
└────────┬────────┘                    └────────┬────────┘
         │                                     │
         └─────────────┬───────────────────────┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
    ┌────┴────┐  ┌────┴────┐  ┌────┴────┐
    │06-context│  │07-memory│  │08-infra │
    │ RFC/项目 │  │M0-M4   │  │Hive/系统│
    └────┬────┘  └────┬────┘  └────┬────┘
         │             │             │
         └─────────────┼─────────────┘
                       │
              ┌────────┴────────┐
              │    L4 执行层     │
              │ 09-output        │
              │ 10-support       │
              │ (Trinity Kernel) │
              └─────────────────┘
```

### 11.2 依赖关系矩阵

```
        00  01  02  03  04  05  06  07  08  09  10
       ─────────────────────────────────────────
00-origin        ↓
01-philosophy    ↑  ↓
02-heaven        ↑  ↑  ↓
03-vision    ↑       ↑  ↓
04-governance    ↑   ↑      ↓
05-actors       ↑   ↑  ↑       ↓
06-context      ↑       ↑  ↑       ↓
07-memory       ↑           ↑  ↑       ↓
08-infrastructure           ↑  ↑  ↑       ↓
09-output               ↑        ↑  ↑       ↓
10-support                          ↑  ↑       ↓

↑ = 向上依赖, ↓ = 向下输出
```

---

## 十二、总结与评分

### 12.1 架构评分

| 维度 | 评分 | 说明 |
|:---|:---:|:---|
| **结构完整性** | 9/10 | 十柱架构完整，层级清晰 |
| **形式化程度** | 9/10 | 原语符号系统、OBR建模、形式化摘要 |
| **治理完备性** | 9/10 | RFC流程、B.D.S.K.、中断系统 |
| **一致性** | 8.5/10 | 三维正交，整体自洽 |
| **可演化性** | 8/10 | 层级晋升机制、反馈闭环 |
| **文档化** | 9/10 | 核心文件完整，索引清晰 |

**总体评分: 8.75/10**

### 12.2 核心优势

1. **严格推演**: L-2 → L-1 → L0 → L1 → L2 每层都有合法来源
2. **三维正交**: 十柱×三界×六功能，90维坐标空间
3. **治理完备**: RFC + B.D.S.K. + INT 中断
4. **记忆先进**: M0-M4 对齐人类认知模型
5. **可执行约束**: YAML规则 + CLI工具

### 12.3 潜在改进

1. **层级可简化**: 10层在某些场景可能过度
2. **路径依赖**: 严格层级导致变更成本高
3. **Worker临时性**: Pre-Genesis特有，需Genesis后转换机制
4. **孤岛文件**: 365个文件无引用连接

### 12.4 架构成熟度

| 阶段 | 状态 | 核心任务 |
|:---|:---|:---|
| Phase 0 | 🔄 进行中 | 基础架构搭建 |
| Phase 1 | ⏳ 待启动 | 核心功能MVP |
| Phase 2 | ⏳ 待启动 | 繁衍能力 |
| Phase 3 | ⏳ 待启动 | 生态系统 |

---

**报告生成时间**: 2026-02-15
**分析者**: @Worker-Claude (PAI)
**版本**: 1.0
