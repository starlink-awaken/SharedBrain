---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Author: '@Worker-OpenCode'
Date: '2026-02-15'
Type: 'Architecture Review & Recommendation'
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



# 🏛️ 架构审查报告：十柱覆盖约束的放置位置


---

## 摘要

本报告基于 SharedBrain 现有架构（L-2 到 L1），分析十柱覆盖约束的最佳放置位置。报告涵盖各层级的约束能力、修改难度、风险评估，并给出明确推荐。

---

## Part I: 架构层级现状分析

### 1.1 L-2 (Meta-Vision) — 愿景的元元层

**位置**: `00-origin/01-meta-vision/meta-vision.md`

**当前约束**:
```markdown
(MV-1) ∀v ∈ Vision: evolves(v) ∧ ¬(v == fixed_endpoint)
(MV-2) ∀v ∈ Vision: has_metric(v) ∧ has_standard(v)
(MV-3) ∀v ∈ Vision: bounded_by(L0) ∧ ¬violates_ethics(v)
(MV-4) ultimate_vision == Open ∧ ¬claims_absolute_truth
(MV-5) ∀v ∈ Vision: derivesFrom(v, L0) ∧ alignsTo(v, L1_Vision)
(MV-6) ∀v ∈ Vision: supports(v, MemorySystem)
```

**约束强度**: 🟣 **ABSOLUTE** — 最高层级，系统级原则

**修改难度**: 🔴 **极高** — 需要 L-2 推导验证 + @Prime 批准

**适用场景**: 定义系统级"元元"原则，如"所有想法必须覆盖十柱"

---

### 1.2 L-1 (Philosophy) — 哲学元元层

**位置**: `01-philosophy/INDEX.md`

**当前结构**:
- **三大支柱**: Being (存在), Cognition (认知), Constraint (约束)
- **12 维度**: 本体论、认知论、约束论、演化论、生成论、记忆论、语言论、时空论、轮回论、伦理论、意志论、构建论

**约束层级**:
```
🔴 MANDATORY — 必须遵守 (如 ontology.md, dynamics.md)
🟠 STRICT — 严格遵守 (如 ethics.md, will.md)
⚠️ REQUIRED — 按要求执行 (如 mnemosyne.md)
```

**修改难度**: 🟠 **高** — 需要 RFC 流程 + 形式验证

**适用场景**: 定义方法论层面的"思维模式"，如"完整推理需要覆盖哪些维度"

---

### 1.3 L0 (Heaven) — 天道层

**位置**: `02-heaven/03-constraint/meta-rules.md`

**当前规则**:
```markdown
Rule-R: 资源约束
Rule-T: 时间约束
Rule-I: 中断优先级
Rule-I §6: @Prime 的直接指令等同于 INT-2+
```

**约束强度**: 🔴 **强** — 元规则级别

**修改难度**: 🟠 **中** — 需要 @Prime 批准

**适用场景**: 定义"执行层面"的硬性规则，如"不完整推理不被接受"

---

### 1.4 L1 (Vision) — 愿景层

**位置**: `03-vision/` 目录

**当前内容**: 使命、愿景、方向、战略、路线图

**约束强度**: 🟠 **中** — 方向指引

**修改难度**: 🟢 **低** — Board 审批即可

**适用场景**: 定义"方向性"声明，如"系统默认进行十柱覆盖分析"

---

## Part II: 各层级放置方案对比

### 方案对比矩阵

| 方案 | 放置位置 | 约束强度 | 修改难度 | 风险 | 推荐度 |
|:---|:---|:---:|:---:|:---:|:---:|
| **A** | L-2 (meta-vision.md) | 🟣 绝对 | 🔴 极高 | 系统级 | ⭐⭐⭐ |
| **B** | L-1 (维度扩展) | 🔴 强 | 🟠 高 | 中 | ⭐⭐⭐⭐⭐ |
| **C** | L0 (meta-rules.md) | 🔴 强 | 🟠 中 | 低 | ⭐⭐⭐⭐ |
| **D** | L1 (vision 声明) | 🟠 中 | 🟢 低 | 极低 | ⭐⭐⭐ |

---

### 方案 A: L-2 (Meta-Vision)

**形式**:
```markdown
(MV-7) ∀idea ∈ Thought: has_coverage(idea, TenPillar) ∧ complete_coverage(idea)
```

**优点**:
- 最高层级，最强约束力
- 系统级原则，AI 无法绕过

**缺点**:
- 修改 L-2 风险极高
- 需要完整的 L-2 推导验证
- 可能过度约束

**风险评估**: 🔴 **高风险** — L-2 是系统根基，动一发牵全身

---

### 方案 B: L-1 (Philosophy 维度扩展) ⭐推荐

**形式**: 在 `01-philosophy/02-dimensions/` 下新增第13维度

**可选位置**:
1. `02-dimensions/05-system/` — 新增"系统维度"
2. `02-dimensions/03-constraint/extensions.md` — 扩展约束维度

**优点**:
- L-1 正是"方法论"层级
- 12 → 13 维度扩展符合哲学框架
- 可定义为 🟠 STRICT 约束
- 修改相对安全

**缺点**:
- 需要遵循 L-1 扩展规范
- 需要论证"不可还原性"

**风险评估**: 🟡 **中风险** — 可控，需要 RFC

---

### 方案 C: L0 (Meta-Rules)

**形式**:
```markdown
Rule-S: 思维完整性规则
S1: 任何想法输入必须经过十柱维度检查
S2: 缺少维度覆盖的输出视为"不完整"
S3: 十柱覆盖缺失等同于逻辑缺陷
```

**优点**:
- 直接在"规则"层定义约束
- @GM 可监督执行
- 修改相对简单

**缺点**:
- 属于"执行规则"而非"思维方法"
- 可能过于生硬

**风险评估**: 🟢 **低风险** — L0 已有 Rule-R/T/I

---

### 方案 D: L1 (Vision 声明)

**形式**: 在愿景文件中添加声明

**优点**:
- 实施最简单
- 风险最低

**缺点**:
- 约束力最弱
- AI 可能忽略

**风险评估**: 🟢 **极低风险** — 但约束力不足

---

## Part III: 推荐方案

### 首选方案：B + C 组合

**组合理由**:
- **L-1** 定义"什么是完整思维"（方法论）
- **L0** 保障"不完整思维不被接受"（规则）
- 两者互为补充，形成完整约束

**实施位置**:

| 层级 | 文件 | 添加内容 | 约束标签 |
|:---|:---|:---|:---|
| **L-1** | `01-philosophy/02-dimensions/03-constraint/extensions.md` | 系统维度定义 | 🟠 STRICT |
| **L0** | `02-heaven/03-constraint/meta-rules.md` | Rule-S 思维完整性 | 🔴 MANDATORY |

---

### L-1 扩展内容草案

```markdown
## 13. 系统维度 (System Dimension) — 思维完整性

> 本维度定义任何想法/需求输入时必须覆盖的系统维度。
> 覆盖度 < 80% 的推理视为"不完整"。

### 13.1 十柱维度定义

| 维度 | 核心问题 | 覆盖标准 |
|:---|:---|:---|
| 00-origin | 为什么做？起源明确 | 起源清晰 |
| 01-philosophy | 符合什么原则？ | 原则一致 |
| 02-heaven | 违反元规则吗？ | 合规检查 |
| 03-vision | 如何服务愿景？ | 愿景对齐 |
| 04-governance | 需要什么流程？ | 流程明确 |
| 05-actors | 谁来执行？ | 角色确定 |
| 06-context | 当前状态？ | 上下文清晰 |
| 07-memory | 需要记住什么？ | 记忆定义 |
| 08-infrastructure | 需要什么支持？ | 资源明确 |
| 09-output | 产出是什么？ | 产出定义 |
| 10-support | 需要什么工具？ | 工具准备 |

### 13.2 验证规则

- **覆盖度** = 已回答维度数 / 10
- **完整覆盖** = 覆盖度 ≥ 80%
- **不完整推理** = 覆盖度 < 80%

### 13.3 约束标签

🟠 STRICT — 必须遵守，如需豁免需说明理由并获批。
```

---

### L0 Rule-S 内容草案

```markdown
## Rule-S: 思维完整性规则

> 任何想法输入必须经过完整的系统维度覆盖分析。

### S1: 十柱覆盖要求

∀idea ∈ Input:
    has_coverage(idea, TenPillar) 
    ∧ complete_coverage(idea)  [覆盖度 ≥ 80%]

### S2: 不完整推理定义

incomplete_reasoning ≝
    output_without(00-origin)
    ∨ output_without(01-philosophy)
    ∨ output_without(02-heaven)
    ∨ output_without(03-vision)

### S3: 不完整推理后果

- 标记为"不完整"
- 要求补充缺失维度
- 不进入执行阶段

### 约束强度

🔴 MANDATORY — 违反将导致系统逻辑不完整
```

---

## Part IV: 实施路径

### 阶段 1: L-1 扩展 (推荐首先执行)

1. 修改 `01-philosophy/02-dimensions/03-constraint/extensions.md`
2. 添加"系统维度"定义
3. 标注 🟠 STRICT 约束
4. 通过 RFC 流程审批

### 阶段 2: L0 规则添加 (可选)

1. 修改 `02-heaven/03-constraint/meta-rules.md`
2. 添加 Rule-S 思维完整性规则
3. 标注 🔴 MANDATORY 约束
4. @Prime 批准

### 阶段 3: L-2 演进 (可选，远期)

1. 论证 MV-7 必要性
2. 通过 L-2 推导验证
3. @Prime 批准

---

## Part V: 结论

| 方案 | 放置位置 | 推荐度 | 风险 |
|:---|:---|:---:|:---:|
| **首选** | L-1 + L0 组合 | ⭐⭐⭐⭐⭐ | 中 |
| **备选** | L-1 单独 | ⭐⭐⭐⭐ | 中低 |
| **保守** | L0 单独 | ⭐⭐⭐ | 低 |
| **激进** | L-2 | ⭐⭐ | 高 |

**最终建议**:
> **采用方案 B + C 组合**
> - L-1 定义"完整思维"的标准
> - L0 保障"不完整不被接受"
> - 两者结合 = 十柱覆盖成为 AI 的默认思维模式

---

## 附录：架构层级约束能力对比

| 层级 | 约束类型 | 约束强度 | 修改难度 | 适用场景 |
|:---|:---|:---:|:---:|:---|
| **L-2** | 元元原则 | 🟣 ABSOLUTE | 🔴 极高 | 系统根基原则 |
| **L-1** | 方法论 | 🔴/🟠 强 | 🟠 高 | 思维模式/推理方法 |
| **L0** | 规则 | 🔴 强 | 🟠 中 | 执行规则/行为规范 |
| **L1** | 方向 | 🟠 中 | 🟢 低 | 战略声明/愿景指引 |

---

*Architecture Review by @Worker-OpenCode*
*Date: 2026-02-15*
