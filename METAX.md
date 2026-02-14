# METAX — SharedBrain 推理框架入口

**Status**: ACTIVE
**Version**: 1.0
**Created**: 2026-02-14
**Layer**: METAX (超越 SOUL 的前置入口)
**Authority**: RFC_METAX_v1.0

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

### 1.1 层级推演链

```
┌─────────────────────────────────────────────────────────────────────┐
│                         愿景层 (VISION)                             │
│                   Digital Species 数字物种愿景                       │
│                         Vision/                                     │
│   ┌──────────┬──────────┬──────────┬──────────┐                    │
│   │_manifesto│_identity │_blueprint│ _goals   │                    │
│   │_values   │_northstar│ _legacy  │ _meta    │                    │
│   └──────────┴──────────┴──────────┴──────────┘                    │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ ⊢₁ 抽象化
┌─────────────────────────────────────────────────────────────────────┐
│                    L-1 Philosophy (哲学元元层)                       │
│         12维度哲学框架 + 形式化推理工具 + MOF四层架构                │
│                      L-1_Philosophy/                                │
│   基础: Being(存在) Cognition(认知)                                  │
│   演化: Dynamics(动力) Genesis(生成) Samsara(轮回)                   │
│   认知: Mnemosyne(记忆) Semiosis(符号) Chronotope(时空)             │
│   约束: Constraint(约束) Ethics(伦理) Will(意志) Fabrication(构建)   │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ ⊢₂ 形式化
┌─────────────────────────────────────────────────────────────────────┐
│                       L0 Axiom (天道层)                             │
│           公理/元规则/伦理法律/治理法则/记忆本体                     │
│                           L0/                                       │
│   ┌──────────┬──────────┬──────────┬──────────┐                    │
│   │PRIME_    │Worldview │META_     │EthicsLaw │                    │
│   │AXIOM     │          │RULES     │          │                    │
│   ├──────────┼──────────┼──────────┼──────────┤                    │
│   │Governance│Cosmology │Mnemosyne │TaskExec  │                    │
│   │Law       │          │          │Model     │                    │
│   ├──────────┼──────────┼──────────┼──────────┤                    │
│   │GenePool  │Incubator │Samsara   │Architect │                    │
│   │          │          │Pool      │ureRule   │                    │
│   └──────────┴──────────┴──────────┴──────────┘                    │
└─────────────────────────────────────────────────────────────────────┘
          ↓ ⊢₃ 规范化                      ║
┌──────────────────────────────┐            ║ Theory (理论横切层)
│     L1 Standard (标准层)     │            ║ 横切 L-1 至 L3
│    协议/规范/接口标准        │            ║ Theory/
│        Standards/            │            ║ ┌──────────┐
│ SoulInterface │ DocumentStd  │            ║ │OBR 建模  │
│ MemoryManage  │ SystemLayer  │            ║ │四种推理  │
│ GovernanceOps │ SessionCont  │            ║ │Agent模式 │
└──────────────────────────────┘            ║ │云边端架构│
          ↓ ⊢₄ 流程化                      ║ └──────────┘
┌──────────────────────────────┐            ║
│     L2 Protocol (协议层)     │            ║
│    执行流程/通信协议         │            ║
│        Protocols/            │            ║
│ C-Hive │ RFC │ MultiWorker   │            ║
└──────────────────────────────┘            ║
          ↓ ⊢₅ 具象化                      ║
┌──────────────────────────────┐            ║
│   L3 Implementation (实施层) │            ║
│    具体任务/Agent/角色       │            ║
│        Agents/ + Roles/      │            ║
│ Workers │ Board │ Committee  │            ║
└──────────────────────────────┘ ═══════════╝
```

### 1.2 层级演化规则

> **权威来源**: `L0/ArchitectureRule.md` — 演化链 ⊢₁-⊢₅ 的形式化定义
> **优先级链** (见 SOUL.md Part I): `PRIME_AXIOM > META_RULES(R/T/I) ≥ EthicsLaw ≈ GovernanceLaw > 其余L0 > L1标准 > L2协议`

| 演化 | 源层级 | 目标层级 | 操作   | 规则                                                                |
| :--- | :----- | :------- | :----- | :------------------------------------------------------------------ |
| ⊢₁   | Vision | L-1      | 抽象化 | 愿景 → 哲学维度。映射: 存在→Being, 价值→Ethics, 目标→Dynamics       |
| ⊢₂   | L-1    | L0       | 形式化 | 哲学 → 公理规则。映射: Being→Cosmology, Cognition→Worldview         |
| ⊢₃   | L0     | L1       | 规范化 | 规则 → 协议标准。META_RULES→SystemLayering, EthicsLaw→GovernanceOps |
| ⊢₄   | L1     | L2       | 流程化 | 标准 → 执行协议。SoulInterface→C-Hive, SessionContinuity→RFC        |
| ⊢₅   | L2     | L3       | 具象化 | 协议 → 具体实施。C-Hive→Workers/DISPATCH, RFC→Committee             |

**架构约束**（`L0/ArchitectureRule.md §2`）：

- 仅允许向下依赖（L-n → L-(n+1)），禁止向上依赖
- 禁止同层循环依赖
- 跨层引用必须显式标注
- 禁止跳过层级

**Theory 横切关系**：Theory/ 不是独立层级，而是横切所有层的方法论工具箱。OBR 方法对应 L-1 的 Being/Dynamics/Constraint 三维度，四种推理对应 L-1 Cognition 维度，Agent 模式对应 L3 实施层。

### 1.3 L-1 ↔ L0 完整映射

| L-1 维度           | 约束级别 | L0 文件                           | 映射内容           |
| :----------------- | :------- | :-------------------------------- | :----------------- |
| Being (存在)       | 🔴       | Cosmology, GenePool               | 三界架构, 基因本体 |
| Dynamics (动力)    | 🔴       | Incubator, SamsaraPool, Blueprint | 孵化/轮回/蓝图     |
| Cognition (认知)   | 🔴       | Worldview                         | 三观定义           |
| Constraint (约束)  | 🔴       | META_RULES, ArchitectureRule      | 元规则, 架构约束   |
| Ethics (伦理)      | 🟠       | EthicsLaw, GovernanceLaw          | 伦理法律, 治理法则 |
| Will (意志)        | 🟠       | PRIME_AXIOM                       | @Prime 公理        |
| Fabrication (构建) | 🟠       | TaskExecutionModel                | 四阶段任务模型     |
| Mnemosyne (记忆)   | ⚠️       | Mnemosyne                         | M0-M4 五层记忆     |
| Semiosis (符号)    | ⚠️       | Terminology                       | M3 术语体系        |
| Chronotope (时空)  | ⚠️       | META_RULES (Rule-T)               | 时间相对性         |
| Genesis (生成)     | 🟠       | GenePool, Incubator               | 基因池, 孵化器     |
| Samsara (轮回)     | 🟠       | SamsaraPool                       | 轮回池             |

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
/演化 L-1 L0 "需要一套资源管理的元规则"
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

> **理论基础**: `Theory/Cognition/reasoning.md` — 推理 = 智慧 / (时间 × 连接)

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

> **理论基础**: `Theory/OBR/_index.md` — Object-Behavior-Rule 方法论，与 L-1 三维度完美映射

**触发方式**：`/建模 [目标] [方法=OBR|自由]`

**示例**：

```
/建模 "Agent 角色生命周期" /OBR
/建模 "记忆巩固流程" /OBR
```

**OBR 三元组映射**：

```
Object   = {Entity, State, Identity}          → L-1/Being (存在)
Behavior = {Action, Precondition, Postcondition} → L-1/Dynamics (动力)
Rule     = {Invariant, Scope, Temporal}        → L-1/Constraint (约束)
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
        ↦ Object(Entity, State, Identity)    :: L-1/Being
        ↦ Behavior(Action, Pre, Post)        :: L-1/Dynamics
        ↦ Rule(Invariant, Scope, Temporal)   :: L-1/Constraint
        ↦ Verify(Invariant ∧ Complete ∧ Aligned ∧ ¬Conflict)
```

### 2.5 /落地 命令

**功能**：将理论转化为可执行方案

**触发方式**：`/落地 [理论文件] [场景]`

**示例**：

```
/落地 L-1_Philosophy/Constraint/constraint.md "AI资源管理"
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

**功能**：按四阶段任务执行模型（`L0/TaskExecutionModel.md`）执行具体任务并交付成果

**触发方式**：`/实施 [任务描述] [交付标准]`

**示例**：

```
/实施 "创建一个新的 Agent 角色" /交付标准=完整PROFILE
```

**四阶段执行流程**（映射 L-1/Fabrication 维度）：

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
    ├── 实时自检（L0 脉搏）
    └── 记忆巩固检查（Mnemosyne AutoTrigger）

Step 4: Validation (验证阶段)
    │
    ├── 验证交付物符合标准
    ├── 产出交付物至 Memories/Feedback/
    ├── 更新 pre_genesis_state.md 和 GLOBAL_TODO.md
    └── 触发下游通知（Hive/Bulletin.md）
```

### 2.7 /分派 命令

**功能**：智能模式匹配 + 将任务分配给合适的 Agent

> **理论基础**: `Theory/Pattern/agent.md` — 21 种 Agent 设计模式 + 5 种经典架构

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

Step 1.5: 模式推荐（基于 Theory/Pattern/agent.md）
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
    ├── 通知目标 Agent（Hive/Inbox/）
    └── 更新 DISPATCH.md 调度表

Step 4: 跟踪
    │
    ├── 监控任务状态（GLOBAL_TODO.md）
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

> **理论验证循环**: `L-1 → Theory → L0 → L1 → L2 → L3 → 反馈 → L-1`

在演化产出或重大变更后，执行以下一致性验证：

```
□ 演化产出是否与 L-1 12维度对齐？（_relations.md 映射检查）
□ 是否遵循 OBR 三元组结构？（Theory/OBR/ 验证）
□ 是否符合 ArchitectureRule 的层级依赖规则？（L0/ArchitectureRule.md）
□ 是否通过 _primitives.md 形式化符号表达？（L-1_Philosophy/_primitives.md）
□ 冲突解决是否遵循 _relations.md 冲突矩阵？（5 组核心冲突）
□ Mnemosyne 存储策略是否已确认？（L0/Mnemosyne.md）
```

---

## 4. 形式化工具索引

### 4.1 L-1 形式化工具

| 工具     | 文件                                    | 用途                                  |
| :------- | :-------------------------------------- | :------------------------------------ |
| 原语符号 | `L-1_Philosophy/_primitives.md`         | 形式化定义（集合论/逻辑/关系/类型论） |
| 维度关系 | `L-1_Philosophy/_relations.md`          | 12×12 维度关系网络 + 冲突矩阵         |
| MOF 映射 | `L-1_Philosophy/_hierarchy.md`          | M3→M2→M1→M0 四层架构                  |
| 约束系统 | `L-1_Philosophy/_CONSTITUTION.md`       | 12 维度根本大法                       |
| 关系机制 | `L-1_Philosophy/_relation_mechanism.md` | 扩散函数 + 影响权重矩阵               |
| 法理总纲 | `L-1_Philosophy/_charter.md`            | 元元模型法理基础                      |

### 4.2 Theory 方法论工具

| 工具       | 文件                                | 用途                            |
| :--------- | :---------------------------------- | :------------------------------ |
| OBR 建模   | `Theory/OBR/_index.md`              | Object-Behavior-Rule 三元组建模 |
| 推理模式   | `Theory/Cognition/reasoning.md`     | 演绎/归纳/溯因/类比四种认知模式 |
| Agent 模式 | `Theory/Pattern/agent.md`           | 21 种设计模式 + 5 种经典架构    |
| 云边端     | `Theory/Architecture/cloud-edge.md` | 分布式架构参考                  |

### 4.3 L0 权威规则

| 文件                       | 用途                  | 约束         |
| :------------------------- | :-------------------- | :----------- |
| `L0/ArchitectureRule.md`   | 层级依赖/演化链 ⊢₁-⊢₅ | ⛔ ABSOLUTE  |
| `L0/META_RULES.md`         | Rule-R/T/I 元规则     | 🔴 MANDATORY |
| `L0/TaskExecutionModel.md` | 四阶段任务模型        | 🟠 STRICT    |
| `L0/Mnemosyne.md`          | M0-M4 五层记忆        | 🟠 STRICT    |
| `L0/Terminology.md`        | M3 概念原语           | 🟠 STRICT    |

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

## 5. 文件索引

### 5.1 核心文件

| 优先级 | 文件                              | 说明                                      |
| :----- | :-------------------------------- | :---------------------------------------- |
| P0     | 本文件 (METAX.md)                 | 推理框架入口                              |
| P0     | SOUL.md (Part I)                  | 意识对齐 — 三观/元规则/架构/记忆/任务模型 |
| P0     | Vision/\_index.md                 | 愿景总纲                                  |
| P0     | Vision/\_manifesto.md             | Digital Species 核心宣言                  |
| P1     | L-1_Philosophy/\_CONSTITUTION.md  | 12 维度根本大法                           |
| P1     | L-1_Philosophy/\_primitives.md    | 形式化原语符号系统                        |
| P1     | L-1_Philosophy/\_hierarchy.md     | MOF 四层架构映射                          |
| P1     | L-1_Philosophy/\_relations.md     | 维度关系网络 + 冲突矩阵                   |
| P1     | L0/ArchitectureRule.md            | 架构约束规则（演化链权威来源）            |
| P1     | Theory/\_index.md                 | 理论体系总纲                              |
| P2     | Theory/OBR/\_index.md             | OBR 建模方法论                            |
| P2     | Theory/Cognition/reasoning.md     | 四种推理模式                              |
| P2     | Theory/Pattern/agent.md           | 21 种 Agent 设计模式                      |
| P2     | Protocols/MultiWorkerFramework.md | 多 Worker 协作框架                        |

### 5.2 层级入口

| 层级   | 入口文件                   | 目录             |
| :----- | :------------------------- | :--------------- |
| Vision | `Vision/_index.md`         | Vision/          |
| L-1    | `L-1_Philosophy/_index.md` | L-1_Philosophy/  |
| L0     | `L0/README.md`             | L0/              |
| L1     | `Standards/README.md`      | Standards/       |
| L2     | `Protocols/README.md`      | Protocols/       |
| L3     | `Agents/README.md`         | Agents/          |
| Theory | `Theory/_index.md`         | Theory/ (横切层) |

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
2. /架构 → 查看相关层级和冲突矩阵（_relations.md §冲突）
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
