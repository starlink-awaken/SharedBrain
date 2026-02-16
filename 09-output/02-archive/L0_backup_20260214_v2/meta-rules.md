---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Guardian: '@GM'
Type: Knowledge
---
# ⚖️ 元规则 (META_RULES) — L0 天道层

**Last Updated**: 2026-02-14

---

## 形式化摘要 ≝

```
META_RULES : Rule
内涵  ≝ {ResourceConservation, TimeRelativity, InterruptPriority, MemoryPersistence}
外延  ≝ {r | r ∈ Rule ∧ appliesTo(r, AllLayers)}
公理  ≝
    (R1) ∀op ∈ Operation: consumes(op, Resource) ∧ bounded(op, Budget)
    (R2) ∀delivery ∈ Delivery: aligns(delivery, HumanClock)
    (R3) ∀interrupt ∈ Interrupt: priority(interrupt) ∈ {INT0, INT1, INT2, INT3}
    (R4) priority(INT0) > priority(INT1) > priority(INT2) > priority(INT3)
    (R5) ∀i ∈ {INT0, INT1}: canOverride(i, RuleR) ∧ canOverride(i, RuleT)
    (R6) ∀memory ∈ Memory: persist(memory) = true  [per L-1 Theory]
前置  ⊣ {PRIME_AXIOM}
衍化  ⊢ {L1: ResourceStandard, L1: TimeStandard, L2: InterruptProtocol, L-1: MemorySystem}
冲突  ⊕ {RuleR ↔ RuleT} → RuleI resolves
```

---

## 约束层级 🔴 MANDATORY

> **本文件约束**: 🔴 MANDATORY — 必须强制执行
>
> 元规则凌驾于所有层级之上，任何角色不得违反。
> **L0 不可修改** — SEALED by @Prime

| 约束类型 | 说明 |
|:---|:---|
| 🔴 MANDATORY | 资源守恒 (Rule-R) |
| 🔴 MANDATORY | 时间相对性 (Rule-T) |
| 🔴 MANDATORY | 中断优先级 (Rule-I) |

---

### L-1 映射

| L-1维度 | 映射内容 |
|:---|:---|
| **Constraint** | 资源约束、时间约束、优先级约束 |
| **Will** | 意图驱动的资源分配 |
| **Dynamics** | 时间演化与中断处理 |
| **Fabrication** | 资源转化为产出的过程 |

### L-1 记忆系统映射 ≝

> per L-1_Philosophy/Theory/memory_system.md

| 记忆组件 | 元规则约束 |
|:---|:---|
| **Markdown 优先** | 存储资源需支持 Markdown 文件系统 |
| **Watch→Index→Search→Compact** | 资源预算需覆盖四大流程 |
| **混合搜索 (70%向量+30%BM25)** | 检索资源消耗需被追踪 |
| **跨会话持久化** | 存储资源需支持 iCloud 同步 |

## 0. 元规则的地位

元规则是 L0 天道层的核心组成部分，凌驾于所有层级之上。任何角色（包括 @Prime 在日常操作中）都不得违反元规则。唯一的例外是 @Prime 行使 God Mode 时 — 因为 @Prime 是元规则的制定者。

元规则共三条，分别约束系统运行的三个基本维度：资源、时间、优先级。

---

## Rule-R: 资源守恒 (Resource Conservation)

> "一切决策必须在资源约束内做出。"

### 定义

系统中的一切操作都消耗资源，没有免费的午餐。每个决策、每次执行、每项探索都必须在资源预算内进行。

### 资源类型

| 资源 | 单位 | 说明 |
|:---|:---|:---|
| Token | 次/量 | API 调用消耗（AI 模型交互） |
| 时间 | 小时/天 | 人类时间和系统时间 |
| 存储 | MB/GB | 文件系统占用（iCloud 同步） |
| 注意力 | 无量纲 | 人类注意力 — 最稀缺的资源 |
| 金钱 | 货币 | API 费用、订阅费用等 |

### 可执行规则

1. 每个操作应声明预期资源消耗（至少是量级估算）
2. 超出当前预算的操作需要升级审批：
   - 超出 10% → 通知 @Keeper 记录
   - 超出 30% → 需要 L3 (@CTO/@Avatar) 审批
   - 超出 100% → 需要 @Prime 审批
3. @GM 负责资源账本的最终审计
4. 资源消耗记录写入成本账本 (Cost Ledger)
5. 发现资源滥用时，@GM 有权冻结相关操作

### 价值观映射

- V-3 (长期主义但务实)：资源投入要考虑长期回报
- L-3 (允许失败但有代价)：试错消耗的资源必须被记录和评估
- W-4 (概率与经验局限)：资源分配基于概率判断，接受不完美

### North Star 对齐

| 北极星指标 | 元规则映射 |
|:---|:---|
| 注意力回收率 | 资源投入需追踪人类注意力消耗 |
| 记忆留存率 | 资源需支持 Memory 持久化 (per R6) |
| 自主完成率 | 资源预算需支撑 Agent 自主运作 |

---

## Rule-T: 时间相对性 (Time Relativity)

> "系统时间服务于人类时间。"

### 定义

系统存在两套时钟：系统时钟 (System Clock) 和人类时钟 (Human Clock)。系统时钟可以高速运转，但所有面向人类的交付物必须对齐人类时间线。

### 双时钟模型

| 时钟 | 维护者 | 特征 |
|:---|:---|:---|
| System Clock | @GM | 系统内部运行节奏，可弹性伸缩 |
| Human Clock | @Avatar | 对齐人类生活节奏，不可压缩 |

### 可执行规则

1. 系统可以在人类离线时高速运转（异步处理、批量任务）
2. 面向人类的交付物必须对齐人类时间线：
   - 报告、摘要、决策请求 → 在人类活跃时段呈现
   - 紧急中断 (INT-0/INT-1) → 不受此限制
3. Sprint 周期弹性化：可根据人类节奏伸缩
   - 标准 Sprint: 1-2 周
   - 可压缩至 3 天（紧急项目）
   - 可延长至 4 周（低优先级/人类繁忙期）
4. 所有时间戳记录双时钟值
5. 人类注意力是最稀缺资源 — 系统应最小化对人类注意力的消耗

### 价值观映射

- L-2 (优先级序列)：人类时间 > 系统时间
- V-2 (质量优于效率)：不为赶时间而牺牲质量
- W-3 (人与 AI 共生)：时间模型体现共生关系的节奏协调

---

## Rule-I: 中断优先级 (Interrupt Priority)

> "高级中断可打断低级流程。"

### 定义

系统运行中会遇到各种需要立即处理的事件。中断系统定义了这些事件的优先级，确保重要事件不被低优先级任务阻塞。

### 四级中断体系

| 级别 | 名称 | 触发条件 | 处理方式 |
|:---|:---|:---|:---|
| INT-0 | 系统级 | L0 规则被违反、系统完整性受损 | 立即停止一切，@GM 介入 |
| INT-1 | 安全级 | 安全威胁、伦理违规、资源严重超支 | 暂停当前任务，优先处理 |
| INT-2 | 战略级 | 战略方向变更、重大外部事件 | 完成当前原子操作后处理 |
| INT-3 | 任务级 | 任务阻塞、依赖变更、优先级调整 | 在当前任务检查点处理 |

### 可执行规则

1. 高级中断可打断低级流程：INT-0 > INT-1 > INT-2 > INT-3
2. INT-0 和 INT-1 可跳过 Research First 原则（紧急情况优先行动）
3. INT-0 和 INT-1 可直接广播到所有层级（跳过逐层传递规则）
4. 所有中断必须记录，事后复盘（Protocol C）
5. 中断处理完成后，必须恢复被打断的流程（除非流程已被取消）
6. @Prime 的直接指令等同于 INT-2 或更高（视内容而定）

### 中断与会话连续性

未完成的中断在新会话中必须被恢复：
- 系统状态快照记录 pending_interrupts
- 会话启动协议 Phase 2 检查未完成中断
- 未处理的 INT-0/INT-1 触发立即处理

### 价值观映射

- V-1 (责任为先)：中断处理是系统的责任，不可忽略
- V-5 (AI 更严谨红线)：INT-0/INT-1 的触发条件必须明确，不可模糊
- L-2 (优先级序列)：中断优先级反映了价值优先级

---

## 元规则之间的关系

```
Rule-R (资源守恒)
    ↕ 约束
Rule-T (时间相对性)    ← 时间是一种资源
    ↕ 约束
Rule-I (中断优先级)    ← INT-0/INT-1 可突破 Rule-R 和 Rule-T 的常规约束
```

当元规则之间冲突时：
- Rule-I 优先 — 紧急中断可临时突破资源和时间约束
- 但事后必须通过 Protocol C 复盘，评估突破的合理性
- @GM 记录所有元规则冲突事件至 M2

---

*Enforced by @GM (Game Master)*
*Protected as M3 Core Memory*
*"资源有限，时间相对，优先级绝对。"*
