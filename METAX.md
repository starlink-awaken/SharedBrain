---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: METAX.md/INDEX.md
Updated: '2026-02-15'
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---

# METAX — SharedBrain 推理框架入口


---

## 形式化摘要 ≝

```
METAX : ReasoningFramework
内涵  ≝ {Architecture, Derivation, Formalization, Modeling, Execution, Dispatch}
外延  ≝ {m | m ∈ Framework ∧ m.type = Reasoning}
公理  ≝
    (M1) ∀layer ∈ Layers: derivesFrom(layer, METAX)
    (M2) ∀task ∈ Task: uses(task, Derivation) ∨ uses(task, Formalization)
    (M3) evolves(METAX) ∧ ¬(METAX == fixed_endpoint)
前置  ⊣ {SOUL, 01-philosophy, 02-heaven}
衍化  ⊢ {03-vision, 04-governance, 05-actors}
约束  🟠 STRICT — 推理必须遵循 METAX 框架
```

---

## 0. 快速入口

| 你需要...    | 命令    | 跳转 |
| :----------- | :------ | :--- |
| 理解系统架构 | `/架构` | §1   |
| 推演新层级   | `/演化` | §2.2 |
| 形式化推理   | `/推演` | §2.3 |
| OBR 建模     | `/建模` | §2.4 |
| 落地实施     | `/落地` | §2.5 |
| 执行任务     | `/实施` | §2.6 |
| 分派任务     | `/分派` | §2.7 |
| 查看愿景     | `/愿景` | §2.8 |
| 寻求帮助     | `/帮助` | §2.9 |

---

## 1. 系统架构全景

### 1.1 推演演变链 (Derivation Chain)

系统通过五层推演 (⊢) 从愿景进化到执行。每一层必须向下依赖：

```
03-vision (愿景)
    ↓ ⊢₁ 抽象化
01-philosophy (哲学)
    ↓ ⊢₂ 形式化
02-heaven (法则)
    ↓ ⊢₃ 规范化
04-governance/standards (标准)
    ↓ ⊢₄ 流程化
04-governance/protocols (协议)
    ↓ ⊢₅ 具象化
05-actors (执行)
```

> **推演公理**：任何 L-n 的存在必须在 L-(n-1) 中找到其合法的推演依据。

### 1.2 层级演化规则

> **权威来源**: `02-heaven/05-fabrication/architecture.md` — 演化链 ⊢₁-⊢₅ 的形式化定义
> **优先级链** (见 SOUL.md Part I): `prime-axiom > meta-rules(R/T/I) ≥ ethics-law ≈ governance-law > 其余 02-heaven > L1 标准 > L2 协议`

| 演化 | 源层级 | 目标层级 | 操作   | 规则                                                                |
| :--- | :----- | :------- | :----- | :------------------------------------------------------------------ |
| ⊢₁   | Vision | 01-philo | 抽象化 | 愿景 → 哲学维度。映射: 存在→Being, 价值→Ethics, 目标→Dynamics       |
| ⊢₂   | 01-philo| 02-heaven| 形式化 | 哲学 → 公理规则。映射: Being→Cosmology, Cognition→Worldview         |
| ⊢₃   | 02-heaven| 04-gov/S | 规范化 | 规则 → 协议标准。meta-rules→system-layering, ethics-law→gov-ops     |
| ⊢₄   | 04-gov/S| 04-gov/P | 流程化 | 标准 → 执行协议。soul-interface→c-hive, session-continuity→rfc      |
| ⊢₅   | 04-gov/P| 05-actors| 具象化 | 协议 → 具体实施。c-hive→05-actors/03-workers, rfc→06-context/01-rfc |

**架构约束**（`02-heaven/05-fabrication/architecture.md §2`）：

- 仅允许向下依赖（L-n → L-(n+1)），禁止向上依赖
- 禁止同层循环依赖
- 跨层引用必须显式标注
- 禁止跳过层级

**Theory 横切关系**：Theory 不再是独立层级，而是位于 `01-philosophy/03-theory/`。OBR 方法对应 01-philosophy 的 Being/Dynamics/Constraint 三维度，四种推理对应 01-philosophy Cognition 维度，Agent 模式对应 05-actors 实施层。

### 1.3 L-1 ↔ 02-heaven 完整映射

| L-1 维度           | 约束级别 | 02-heaven 文件                              | 映射内容           |
| :----------------- | :------- | :------------------------------------------ | :----------------- |
| Being (存在)       | 🔴       | 01-being/cosmology.md, 04-dynamics/gene-pool.md | 三界架构, 基因本体 |
| Dynamics (动力)    | 🔴       | 04-dynamics/incubator.md, samsara-pool.md   | 孵化/轮回/蓝图     |
| Cognition (认知)   | 🔴       | 02-cognition/worldview.md                   | 三观定义           |
| Constraint (约束)  | 🔴       | 03-constraint/meta-rules.md, 05-fabrication/architecture.md | 元规则, 架构约束   |
| Ethics (伦理)      | 🟠       | 03-constraint/ethics-law.md, 03-constraint/governance-law.md | 伦理法律, 治理法则 |
| Will (意志)        | 🟠       | 01-being/prime-axiom.md                     | @Prime 公理        |
| Fabrication (构建) | 🟠       | 05-fabrication/task-model.md                | 四阶段任务模型     |
| Mnemosyne (记忆)   | ⚠️       | 06-mnemosyne/mnemosyne.md                    | M0-M4 五层记忆     |
| Semiosis (符号)    | ⚠️       | 02-cognition/terminology.md                 | M3 术语体系        |
| Chronotope (时空)  | ⚠️       | 03-constraint/meta-rules.md (Rule-T)        | 时间相对性         |
| Genesis (生成)     | 🟠       | 04-dynamics/gene-pool.md, incubator.md      | 基因池, 孵化器     |
| Samsara (轮回)     | 🟠       | 04-dynamics/samsara-pool.md                 | 轮回池             |

---

## 2. 快捷命令系统

### 2.1 命令概览

```
┌─────────────────────────────────────────────────────────────────────┐
│                        快捷命令索引                                   │
├─────────┬──────────────────────────────────────────────────────────┤
│ /演化   │ 基于上一层级推演出下一层级内容                             │
│ /推演   │ 四种推理模式：演绎/归纳/溯因/类比                         │
│ /建模   │ OBR 三元组建模 (Object-Behavior-Rule)                     │
│ /落地   │ 将理论转化为可执行方案                                   │
│ /实施   │ 四阶段任务执行 (Concept→Design→Execute→Validate)         │
│ /分派   │ 智能模式匹配 + 任务分配给合适 Agent                      │
│ /愿景   │ 查看和理解系统愿景                                       │
│ /架构   │ 查看系统架构和层级关系                                   │
│ /帮助   │ 获取帮助和指引                                           │
└─────────┴──────────────────────────────────────────────────────────┘
```

### 2.2 /演化 命令

**功能**：基于上一层级推演出下一层级内容

**触发方式**：`/演化 [源层级] [目标层级] [需求描述]`

**示例**：

```
/演化 01-philosophy 02-heaven "需要一套资源管理的元规则"
```

**交互流程**：

```
Step 1: 解析源层级和目标层级
    │
    ├── 验证源层级存在（读取对应文件）
    ├── 验证目标层级不存在或需要更新
    └── 加载源层级的形式化定义

Step 2: 信息收集（交互式询问）
    │
    └── AskUserQuestion: "请补充以下信息："
        ├── 核心需求是什么？
        ├── 约束条件有哪些？
        ├── 预期产出是什么？
        └── 优先级如何？

Step 3: 形式化推演
    │
    ├── 提取源层级的公理/原则
    ├── 应用演化规则（⊢₁~⊢₅）
    ├── 生成目标层级的形式化定义
    └── 验证一致性

Step 4: 产出交付
    │
    ├── 生成目标层级文件草稿
    ├── 标注需要人工确认的部分
    └── 输出验证报告
```

**形式化表达**：

```
/演化 : Layer → Layer
    ⊢(Source, Target, Requirements)
        ↦ FormalDefinition
        ↦ InteractiveClarification
        ↦ ValidationReport
```

### 2.3 /推演 命令

**功能**：四种推理模式，覆盖从公理推导到跨域迁移的完整认知能力

> **理论基础**: `01-philosophy/03-theory/01-cognition/reasoning.md` — 推理 = 智慧 / (时间 × 连接)

**触发方式**：`/推演 [命题] [模式]`

**四种推理模式**：

| 子命令        | 模式       | 方向            | 用途                   | 示例                                       |
| :------------ | :--------- | :-------------- | :--------------------- | :----------------------------------------- |
| `/推演 /演绎` | Deductive  | 公理 → 结论     | 从已知规则推出必然结果 | "Rule-R → 资源有限 → 需要优先级"           |
| `/推演 /归纳` | Inductive  | 实例 → 规律     | 从多个案例提炼一般模式 | "Worker-A/B/C 都遇到相同问题 → 需要新标准" |
| `/推演 /溯因` | Abductive  | 现象 → 最佳解释 | Debug/诊断/根因分析    | "系统性能下降 → 最可能原因是 X"            |
| `/推演 /类比` | Analogical | 域A → 域B       | 跨域知识迁移           | "生物免疫系统 → AI 安全机制"               |

**演绎推理**（默认模式）：

```
/推演 /演绎 : Premise → Conclusion
    输入: 命题 + 推理规则
    过程: 逻辑检查 → 一致性验证 → 结论输出
    验证: 结论必须从前提必然推出
```

支持的逻辑规则：

| 规则 | 符号    | 说明         |
| :--- | :------ | :----------- |
| 蕴含 | A → B   | 如果 A 则 B  |
| 等价 | A ↔ B   | A 当且仅当 B |
| 合取 | A ∧ B   | A 和 B       |
| 析取 | A ∨ B   | A 或 B       |
| 否定 | ¬A      | 非 A         |
| 全称 | ∀x.P(x) | 对于所有 x   |
| 存在 | ∃x.P(x) | 存在 x       |
| 必然 | □P      | 必然 P       |
| 可能 | ◇P      | 可能 P       |

**归纳推理**：

```
/推演 /归纳 : Instances → Pattern
    输入: 多个具体案例/实例
    过程: 模式提取 → 假设生成 → 反例检验
    验证: 模式覆盖率 > 70% 且无致命反例
    输出: 归纳结论 + 置信度 + 已知反例
```

**溯因推理**：

```
/推演 /溯因 : Observation → BestExplanation
    输入: 观察到的现象/异常
    过程: 假设生成 → 证据匹配 → 排除竞争假设 → 选择最佳解释
    验证: P(Hypothesis|Evidence) 最大化
    输出: 排序的解释列表 + 各自证据强度
```

**类比推理**：

```
/推演 /类比 : DomainA → DomainB
    输入: 源域知识 + 目标域问题
    过程: 结构映射 → 相似性评估 → 迁移适配 → 边界检查
    验证: 结构相似度 > 60% 且关键属性无冲突
    输出: 类比映射表 + 迁移方案 + 失效边界
```

### 2.4 /建模 命令

**功能**：使用 OBR (Object-Behavior-Rule) 三元组进行结构化建模

> **理论基础**: `01-philosophy/03-theory/02-modeling/` — Object-Behavior-Rule 方法论，与 01-philosophy 三维度完美映射

**触发方式**：`/建模 [目标] [方法=OBR|自由]`

**示例**：

```
/建模 "Agent 角色生命周期" /OBR
/建模 "记忆巩固流程" /OBR
```

**OBR 三元组映射**：

```
Object   = {Entity, State, Identity}          → 01-philosophy/Being (存在)
Behavior = {Action, Precondition, Postcondition} → 01-philosophy/Dynamics (动力)
Rule     = {Invariant, Scope, Temporal}        → 01-philosophy/Constraint (约束)
```

**交互流程**：

```
Step 1: 实体识别 (Object)
    │
    ├── 识别核心实体及其属性
    ├── 定义状态空间
    └── 确认身份标识

Step 2: 行为定义 (Behavior)
    │
    ├── 列举所有行为/操作
    ├── 定义前置条件 (Precondition)
    └── 定义后置条件 (Postcondition)

Step 3: 规则提取 (Rule)
    │
    ├── 提取不变量 (Invariant) — 永远为真的约束
    ├── 定义作用域 (Scope) — 规则适用范围
    └── 定义时序约束 (Temporal) — 事件顺序

Step 4: 验证
    │
    ├── 不变量验证 — 所有行为保持不变量
    ├── 完备性检查 — 所有状态可达
    ├── L-1 对齐 — 与 12 维度一致性验证
    └── 冲突检测 — 规则无矛盾
```

**形式化表达**：

```
/建模 : Target → OBR_Triple
    ⊢(Target, Method)
        ↦ Object(Entity, State, Identity)    :: 01-philosophy/Being
        ↦ Behavior(Action, Pre, Post)        :: 01-philosophy/Dynamics
        ↦ Rule(Invariant, Scope, Temporal)   :: 01-philosophy/Constraint
        ↦ Verify(Invariant ∧ Complete ∧ Aligned ∧ ¬Conflict)
```

### 2.5 /落地 命令

**功能**：将理论转化为可执行方案

**触发方式**：`/落地 [理论文件] [场景]`

**示例**：

```
/落地 01-philosophy/04-governance/constraint.md "AI资源管理"
```

**交互流程**：

```
Step 1: 加载理论文件
    │
    ├── 读取形式化摘要
    ├── 提取公理和约束
    └── 识别关键变量

Step 2: 场景适配（交互式询问）
    │
    └── AskUserQuestion: "请确认以下场景参数："
        ├── 具体应用场景是什么？
        ├── 资源限制是什么？
        ├── 优先级规则是什么？
        └── 异常处理方式？

Step 3: 方案生成
    │
    ├── 映射理论到具体实现
    ├── 生成可执行步骤
    ├── 定义验收标准
    └── 标注依赖项

Step 4: 验证与输出
    │
    ├── 自检一致性
    └── 输出实施计划
```

### 2.6 /实施 命令

**功能**：按四阶段任务执行模型执行具体任务并交付成果

**触发方式**：`/实施 [任务描述] [交付标准]`

**示例**：

```
/实施 "创建一个新的 Agent 角色" /交付标准=完整PROFILE
```

**四阶段执行流程**（映射 01-philosophy/Fabrication 维度）：

```
Step 1: Concept (概念阶段)
    │
    ├── 理解任务目标与需求
    ├── 确定交付标准
    ├── 检查权限范围（Ring 模型）
    └── 选择执行模式：顺序 | 迭代 | 并行

Step 2: Design (设计阶段)
    │
    ├── 加载相关上下文与 OBR 模型（如适用）
    ├── 制定实施方案
    ├── 确认资源预算（Rule-R 约束, Token 8K/4K/12K）
    └── 选择工具和模板

Step 3: Execution (执行阶段)
    │
    ├── 按步骤执行
    ├── 记录关键决策
    ├── 实时自检（02-heaven 脉搏）
    └── 记忆巩固检查（Mnemosyne AutoTrigger）

Step 4: Validation (验证阶段)
    │
    ├── 验证交付物符合标准
    ├── 产出交付物至 07-memory/01-feedback/
    ├── 更新 07-memory/04-state/pre-genesis-state.md 和 05-actors/04-tasks/global-todo.md
    └── 触发下游通知（08-infrastructure/01-hive/Bulletin.md）
```

### 2.7 /分派 命令

**功能**：智能模式匹配 + 将任务分配给合适的 Agent

**触发方式**：`/分派 [任务] [Agent能力要求]`

**示例**：

```
/分派 "代码审查" Agent=安全专家+高效
/分派 "多方案探索" /模式=Orchestrator-Workers
```

**交互流程**：

```
Step 1: 任务分析
    │
    ├── 分析任务类型与复杂度
    ├── 确定所需能力标签
    └── 评估优先级（INT 系统）

Step 1.5: 模式推荐（基于 01-philosophy/03-theory/03-architecture/agent-patterns.md）
    │
    ├─ 单步简单任务        → Reactive 模式
    ├─ 多步骤链式任务      → Prompt Chaining 模式
    ├─ 动态分解复杂任务    → Orchestrator-Workers 模式
    ├─ 需要人工兜底        → Human-in-Loop 模式
    ├─ 多视角评估优化      → Evaluator-Optimizer 模式
    └─ 自主决策+工具调用   → Autonomous Agent 模式

Step 2: Agent 选择（交互式确认）
    │
    └── AskUserQuestion: "请选择执行方式："
        ├── 指定 Agent（提供名称）
        ├── 自动匹配（系统基于能力标签推荐）
        └── 手动分派（人工选择）

Step 3: 分派执行
    │
    ├── 创建任务记录
    ├── 通知目标 Agent（08-infrastructure/01-hive/inbox/）
    └── 更新 05-actors/03-workers/README.md 调度表

Step 4: 跟踪
    │
    ├── 监控任务状态（05-actors/04-tasks/global-todo.md）
    └── 处理异常情况（回退/重新分派）
```

---

## 3. 交互式询问机制

### 3.1 询问场景

在推演过程中，以下情况会触发交互式询问：

| 场景           | 触发条件       | 询问内容     |
| :------------- | :------------- | :----------- |
| **信息不足**   | 缺少必要输入   | 补充关键参数 |
| **歧义消解**   | 多个可能的解释 | 确认意图     |
| **优先级判断** | 多个目标冲突   | 选择偏好     |
| **约束确认**   | 隐含约束需明确 | 验证边界     |
| **异常处理**   | 规则未覆盖情况 | 决策指引     |

### 3.2 询问格式

使用 `AskUserQuestion` 工具进行结构化询问：

```markdown
## 需要确认的信息

### 问题 1: [核心问题]

**为什么重要**: [解释原因]

**选项**:

- [选项 A]: [描述]
- [选项 B]: [描述]
- [选项 C]: [描述]

---

### 问题 2: [核心问题]

**为什么重要**: [解释原因]

**选项**:

- [选项 A]: [描述]
- [选项 B]: [描述]
```

### 3.4 理论一致性验证

> **理论验证循环**: `01-philosophy → Theory → 02-heaven → 04-governance/standards → 04-governance/protocols → 05-actors → 反馈 → 01-philosophy`

在演化产出或重大变更后，执行以下一致性验证：

```
□ 演化产出是否与 01-philosophy 12维度对齐？（02-dimensions/ 映射检查）
□ 是否遵循 OBR 三元组结构？（01-philosophy/03-theory/02-modeling/ 验证）
□ 是否符合 ArchitectureRule 的层级依赖规则？（02-heaven/05-fabrication/architecture.md）
□ 是否通过 primitives.md 形式化符号表达？（01-philosophy/02-dimensions/primitives.md）
□ 冲突解决是否遵循维度冲突矩阵？
□ Mnemosyne 存储策略是否已确认？（02-heaven/06-mnemosyne/mnemosyne.md）
```

---

## 4. 形式化工具索引

### 4.1 01-philosophy 形式化工具

| 工具     | 文件                                    | 用途                                  |
| :------- | :-------------------------------------- | :------------------------------------ |
| 原语符号 | `01-philosophy/02-dimensions/primitives.md`         | 形式化定义（集合论/逻辑/关系/类型论） |
| 维度关系 | `01-philosophy/02-dimensions/` (各维度 _index.md)   | 维度关系网络                          |
| 约束系统 | `01-philosophy/01-constitution/philosophy-constitution.md` | 12 维度根本大法                       |

### 4.2 Theory 方法论工具 (01-philosophy/03-theory/)

| 工具       | 文件                                | 用途                            |
| :--------- | :---------------------------------- | :------------------------------ |
| OBR 建模   | `03-theory/02-modeling/`               | Object-Behavior-Rule 三元组建模 (object/action/rule.md) |
| 推理模式   | `03-theory/01-cognition/reasoning.md`  | 演绎/归纳/溯因/类比四种认知模式 |
| Agent 模式 | `03-theory/03-architecture/agent-patterns.md` | 21 种设计模式 + 5 种经典架构    |

### 4.3 02-heaven 权威规则

| 文件                       | 用途                  | 约束         |
| :------------------------- | :-------------------- | :----------- |
| `02-heaven/05-fabrication/architecture.md`   | 层级依赖/演化链 ⊢₁-⊢₅ | ⛔ ABSOLUTE  |
| `02-heaven/03-constraint/meta-rules.md`         | Rule-R/T/I 元规则     | 🔴 MANDATORY |
| `02-heaven/05-fabrication/task-model.md` | 四阶段任务模型        | 🟠 STRICT    |
| `02-heaven/06-mnemosyne/mnemosyne.md`          | M0-M4 五层记忆        | 🟠 STRICT    |
| `02-heaven/02-cognition/terminology.md`        | M3 概念原语           | 🟠 STRICT    |

### 4.4 形式化符号速查

```
集合论：    ∈ ∉ ⊆ ⊂ ∪ ∩ ∅ × →
索引符号：  ℰ(实体全集) ℛ(关系全集) ℙ(属性全集) ℒ(维度全集)
逻辑：      ¬ ∧ ∨ → ↔ ∀ ∃ □(必然) ◇(可能)
维度关系：  ⊢(衍化) ⊣(依赖) ⊕(冲突) ⊖(解决) ⊗(独立) ⊛(包含)
动态关系：  ↝(触发) ⤅(传播) ≍(同步) ⇸(验证) ⤺(反馈) ⟲(自举)
UML关系：   ◆(组合) ◇(聚合) →(引用) ⇒(授权) ∅(禁止)
类型论：    : :: → × + λ ·
```

---

## 5. 参考索引

### 5.1 导航

- **冷启动核心文件**（P0 级）→ 见 [`SOUL.md` Part V](./SOUL.md)
- **全量目录与物理索引** → 见 [`AGENTS.md` WHERE TO LOOK](./AGENTS.md)
- **形式化工具** → 见本文件 §4

### 5.2 推演背景索引 (Reasoning Context)

全量目录与资产索引见 **[`AGENTS.md`](./AGENTS.md)**。

| 推演阶段 | 核心逻辑依据 | 实施协议 |
| :--- | :--- | :--- |
| **⊢₁ (抽象)** | `01-philosophy/01-constitution/philosophy-constitution.md` | `01-philosophy/02-dimensions/` |
| **⊢₂ (形式)** | `02-heaven/05-fabrication/architecture.md` | `02-heaven/03-constraint/meta-rules.md` |
| **⊢₃ (规范)** | `02-heaven/05-fabrication/task-model.md` | `04-governance/02-standards/` |
| **⊢₄-⊢₅ (执行)** | `04-governance/03-protocols/` | `05-actors/` |

---

## 6. 自检清单

在使用 METAX 框架前，请确认：

```
□ 理解当前在哪个层级？（Vision / L-1 / L0 / L1 / L2 / L3）
□ 知道任务的目标层级是什么？
□ 清楚需要使用哪个命令？（/演化 /推演 /建模 /落地 /实施 /分派）
□ 已加载目标层级的入口文件？
□ 已检查 ArchitectureRule 的层级依赖约束？（向下依赖/禁止循环）
□ 已确认与 L-1 12维度的对齐关系？
□ 已准备好 OBR 建模（如适用）？
□ 推理模式已选择？（演绎 / 归纳 / 溯因 / 类比）
□ 了解交付标准是什么？
□ 已确认 Mnemosyne 存储策略？（M0-M4 哪层，触发条件）
```

---

## 7. 常见场景

### 场景 1: 创建新的标准

```
1. /愿景 → 确认愿景方向
2. /建模 [新标准对象] /OBR → 定义实体/行为/规则三元组
3. /演化 L0 L1 "新标准名称" → 生成标准层文件
4. /落地 [新标准] [具体场景] → 生成实施方案
5. /实施 → Concept→Design→Execute→Validate 四阶段执行
```

### 场景 2: 推演新的规则

```
1. /推演 /演绎 "现有规则" → 从公理推导结论
2. /推演 /归纳 [多个案例] → 提炼新规律
3. /演化 L0 L1 "新规则需求" → 生成标准层文件
4. /落地 [新标准] [应用场景] → 确认实施方案
5. /分派 /模式=Prompt-Chaining → 分配给相关 Agent
```

### 场景 3: 解决冲突

```
1. /推演 /溯因 "冲突现象" → 根因分析
2. /架构 → 查看相关层级和冲突矩阵（01-philosophy/02-dimensions/）
3. /建模 [冲突域] /OBR → 结构化分析冲突实体
4. /演化 [上层级] [冲突层级] "解决冲突" → 生成解决方案
5. /落地 → 确认实施
```

### 场景 4: 建模新概念

```
1. /建模 [新概念] /OBR → 识别 Object/Behavior/Rule
2. /推演 /类比 [参考域] → 跨域知识迁移
3. /推演 /演绎 [不变量] → 验证逻辑自洽
4. /演化 [适当层级] → 生成文件并验证 L-1 对齐
5. 理论一致性验证 → §3.4 清单校验
```

### 场景 5: 诊断系统问题

```
1. /推演 /溯因 "观察到的异常" → 生成假设列表
2. /推演 /演绎 [最佳假设] → 验证假设是否逻辑自洽
3. /建模 [问题域] /OBR → 结构化问题模型
4. /落地 [修复方案] [场景] → 生成修复计划
5. /分派 /模式=Human-in-Loop → 需要人工确认的修复
```

---

_"METAX 是推理的起点，演化是智慧的延伸，建模是思维的骨架。"_

_— SharedBrain Evolution v2.0, 2026-02-14_
