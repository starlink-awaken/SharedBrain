---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-1
Constraint: AXIOM-LOCKED
Guardian: "@GM (\u5F62\u5F0F\u6821\u9A8C) + \u5168\u4F53 Agent (\u5185\u5BB9\u5B88\
  \u62A4)"
---

---


## 0. 形式化摘要 ≝

```
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# L-1 Philosophy — 哲学元元层 (Philosophy Meta-Meta Layer)


---

## 0. 层级定位

### 0.1 架构层级总览

```
┌─────────────────────────────────────────────────────────────────────────┐
│  L+2  应用层 (Application)     — 具体业务应用                            │
├─────────────────────────────────────────────────────────────────────────┤
│  L+1  服务层 (Service)        — 业务逻辑与流程                          │
├─────────────────────────────────────────────────────────────────────────┤
│  L0   天道层 (Axiom)          — 公理/元规则/伦理法律                    │
├─────────────────────────────────────────────────────────────────────────┤
│  L-1  天外天 (Philosophy)      — 哲学元元模型/形式化基础                 │
└─────────────────────────────────────────────────────────────────────────┘
```

### 0.2 L-1 的独特地位

| 特性     | L0 (天道层)    | L-1 (天外天)        |
| :------- | :------------- | :------------------ |
| **性质** | 不可违反的公理 | 逻辑的理论完备基础  |
| **来源** | @Prime 签署    | 形式化验证 + 共识   |
| **修改** | @Prime 授权    | RFC 流程 + 形式验证 |
| **约束** | M3 保护        | 分层约束标签        |
| **目的** | "必须做什么"   | "为什么必须这样做"  |

### 0.3 L-1 与 L0 的关系

```
L-1 (Philosophy)  ──推导──▶  L0 (Axiom)
     │                          │
     │ 理论基础                  │ 实践规则
     │                          │
     ▼                          ▼
"为什么"                   "做什么"
(原因)                    (行动)
```

---

## 1. 分层约束标签系统

### 1.1 标签定义

| 标签          | 符号 | 层级   | 描述         | AI 行为               |
| :------------ | :--- | :----- | :----------- | :-------------------- |
| **MANDATORY** | 🔴    | L-1/L0 | 完全不可违反 | 100% 执行，无条件服从 |
| **STRICT**    | 🟠    | L-1/L0 | 严格遵守     | 必须遵守，可申请豁免  |
| **REQUIRED**  | ⚠️    | L-1    | 必须遵守     | 按要求执行            |
| **FLEXIBLE**  | 🟢    | L-1    | 灵活选择     | 可根据情况选择        |
| **OPTIONAL**  | 🔵    | L-1    | 按需遵守     | 可选择执行            |
| **FORBIDDEN** | ⚫    | L-1    | 禁止这样做   | 绝对禁止              |
| **ABSOLUTE**  | ⛔    | L0     | 绝对禁止     | 不可违背              |

### 1.2 约束层级详解

#### 🔴 MANDATORY (强制) — L-1/L0

**定义**: 完全不可违反的基本法则，违反将导致系统逻辑崩溃。

**示例**:
- 维度必须有明确定义
- 维度之间不得存在根本矛盾
- 推导必须忠于维度内涵

**AI 行为**: 必须100%执行，无条件服从。

---

#### 🟠 STRICT (严格) — L-1/L0

**定义**: 必须严格遵守的重要规则，违反需要说明理由。

**示例**:
- 维度生成必须遵循生成程序
- 硬约束必须被检查
- 自检必须定期执行

**AI 行为**: 必须遵守，如需豁免必须说明理由并获得批准。

---

#### ⚠️ REQUIRED (必须) — L-1

**定义**: 按要求必须执行的规则。

**示例**:
- 新维度需论证不可还原性
- 推导需记录维度依据
- 自检需生成报告

**AI 行为**: 按要求执行，可根据具体情况调整实现方式。

---

#### 🟢 FLEXIBLE (灵活) — L-1

**定义**: 可灵活选择的推荐做法。

**示例**:
- 可使用多种形式化工具
- 维度关系可多种方式表达
- 验证路径可选择

**AI 行为**: 可根据实际情况选择最合适的方式。

---

#### 🔵 OPTIONAL (可选) — L-1

**定义**: 按需执行的额外选项。

**示例**:
- 可选的形式化验证
- 额外的文档注释
- 扩展的关系定义

**AI 行为**: 可选择执行，不执行不影响合规。

---

#### ⚫ FORBIDDEN (禁止) — L-1

**定义**: 明确禁止的行为。

**示例**:
- 禁止生成自我消解的维度
- 禁止声称"终极真理"
- 禁止绕过自检

**AI 行为**: 绝对禁止，一经发现立即报告。

---

#### ⛔ ABSOLUTE (绝对) — L0

**定义**: L0 层的绝对禁止，不可违背。

**示例**:
- 不可删除 M3 核心记忆
- 不可绕过 @Prime 授权
- 不可违反伦理底线

**AI 行为**: 不可违背，无需询问直接执行。

---

## 2. 核心文件索引

### 2.1 形式化基础文件

| 文件                                 | 约束层级    | 描述             |
| :----------------------------------- | :---------- | :--------------- |
| `02-dimensions/primitives.md`        | 🔴 MANDATORY | 核心原语符号系统 |
| `02-dimensions/hierarchy.md`         | 🔴 MANDATORY | MOF 四层架构映射 |
| `03-theory/relation-network.md`      | 🟠 STRICT    | 维度关系网络     |
| `01-constitution/format-standard.md` | 🟠 STRICT    | 形式化格式定义   |

### 2.2 哲学维度文件

| 文件                        | 约束层级    | 描述   |
| :-------------------------- | :---------- | :----- |
| `Being/ontology.md`         | 🔴 MANDATORY | 本体论 |
| `Being/dynamics.md`         | 🔴 MANDATORY | 演化论 |
| `Cognition/cognition.md`    | 🔴 MANDATORY | 认知论 |
| `Cognition/mnemosyne.md`    | ⚠️ REQUIRED  | 记忆论 |
| `Cognition/semiosis.md`     | ⚠️ REQUIRED  | 语言论 |
| `Cognition/chronotope.md`   | ⚠️ REQUIRED  | 时空论 |
| `Evolution/genesis.md`      | 🔴 MANDATORY | 生成论 |
| `Evolution/samsara.md`      | 🟠 STRICT    | 轮回论 |
| `Constraint/constraint.md`  | 🔴 MANDATORY | 约束论 |
| `Constraint/ethics.md`      | 🟠 STRICT    | 伦理论 |
| `Constraint/will.md`        | 🟠 STRICT    | 意志论 |
| `Constraint/fabrication.md` | 🟠 STRICT    | 构建论 |

### 2.3 法理总纲文件

| 文件                                         | 约束层级    | 描述                |
| :------------------------------------------- | :---------- | :------------------ |
| `01-constitution/philosophy-charter.md`      | 🔴 MANDATORY | 元元模型法理总纲    |
| `01-constitution/philosophy-constitution.md` | ⛔ ABSOLUTE  | 根本法则 (仅 L0 有) |

---

## 3. 文件约束标签使用规范

### 3.1 标签放置位置

每个文件开头必须包含约束标签：

```markdown
---
## 约束层级

| 标签        | 层级   | 说明         |
| :---------- | :----- | :----------- |
| 🔴 MANDATORY | L-1/L0 | 完全不可违反 |
| 🟠 STRICT    | L-1/L0 | 必须遵守     |
...
---
```

### 3.2 内容级别标记

在文件内部，使用标记指示具体内容的约束级别：

```markdown
### 核心定义 🔴
(必须严格遵守的内容)

### 推荐实践 🟢
(建议遵守的内容)

### 禁止事项 ⚫
(禁止做的事情)
```

---

## 4. 索引文件结构

### 4.1 快速索引

```
快速查找:
├── 需要理解层次结构 → 02-dimensions/hierarchy.md
├── 需要形式化符号 → 02-dimensions/primitives.md
├── 需要维度关系 → 03-theory/relation-network.md
├── 需要新增维度 → 01-constitution/philosophy-charter.md
└── 需要法理依据 → 01-constitution/philosophy-charter.md
```

### 4.2 约束层级索引

```
🔴 MANDATORY (强制):
   02-dimensions/primitives.md, 02-dimensions/hierarchy.md, 
   02-dimensions/01-being/ontology.md, 02-dimensions/01-being/dynamics.md

🟠 STRICT (严格):
   03-theory/relation-network.md, 
   02-dimensions/04-dynamics/samsara.md, 
   02-dimensions/03-constraint/ethics.md, will.md, fabrication.md

⚠️ REQUIRED (必须):
   02-dimensions/02-cognition/mnemosyne.md, semiosis.md, chronotope.md, 
   01-constitution/philosophy-charter.md

🟢 FLEXIBLE (灵活):
   (所有文件中的推荐性内容)

🔵 OPTIONAL (可选):
   (所有文件中的可选扩展)

⚫ FORBIDDEN (禁止):
   自我消解维度、声称终极真理
```

---

## 5. AI 阅读指南

### 5.1 必读文件 (所有 AI 必须阅读)

| 优先级 | 文件                                    | 约束 | 原因           |
| :----- | :-------------------------------------- | :--- | :------------- |
| P0     | `02-dimensions/hierarchy.md`            | 🔴    | 理解层级架构   |
| P0     | `02-dimensions/primitives.md`           | 🔴    | 理解形式化工具 |
| P1     | `01-constitution/philosophy-charter.md` | 🔴    | 理解法理约束   |
| P1     | `03-theory/relation-network.md`         | 🟠    | 理解维度关系   |

### 5.2 按需阅读文件

| 场景       | 推荐文件                                     |
| :--------- | :------------------------------------------- |
| 定义新概念 | `02-dimensions/primitives.md` + 相关维度文件 |
| 检查一致性 | `03-theory/relation-network.md`              |
| 扩展维度   | `01-constitution/philosophy-charter.md`      |
| 形式化验证 | `03-theory/derivation-logic.md`              |

### 5.3 约束遵循检查

AI 在执行任务时应：

1. **识别约束标签**: 识别所引用文件的约束层级
2. **分层执行**: 优先遵守 MANDATORY/STRICT
3. **记录偏离**: 如需偏离 STRICT，记录理由
4. **报告禁止**: 发现 FORBIDDEN 立即报告

---

## 6. 与 L0 的边界

### 6.1 边界定义

| 特性              | L-1 Philosophy | L0 Axiom    |
| :---------------- | :------------- | :---------- |
| **约束级别**      | 🔴🟠⚠️🟢🔵⚫         | ⛔🔴          |
| **修改难度**      | RFC + 形式验证 | @Prime 授权 |
| **理论/实践**     | 理论根基       | 实践规则    |
| **为什么/做什么** | 为什么         | 做什么      |

### 6.2 交互规则

- L-1 可推导 L0 规则
- L0 不可违反 L-1 原则
- L0 实施细则需基于 L-1 理论

---

## 7. 元数据

| 字段              | 值         |
| :---------------- | :--------- |
| Status            | ACTIVE     |
| Version           | 2.0        |
| Layer             | L-1 天外天 |
| Files             | 20+        |
| Constraint Levels | 7          |

---

*"天外有天，道外有道。L-1 是 L0 的根基，L0 是 L-1 的实践。"*

_— @Worker-Kiro, 2026-02-14_
