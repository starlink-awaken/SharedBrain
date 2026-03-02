---
Type: Rule
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L2
Constraint: '[!!] CAMBRIAN_PROTOCOL_ENFORCEMENT — Role generation without fitness validation is FORBIDDEN'
Summary: '寒武纪协议 - 定义群体自主生成、评估和结晶化新角色的分形迭代过程'
Tags:
- protocol
- standard
---

# 🦠 寒武纪协议 v1.0 (The Cambrian Protocol)

> *"寒武纪大爆发不是设计的结果，而是选择的结果。生命在混沌中爆发，在压力中结晶。"*

## 0. 形式化摘要 ≝

```logic
Cambrian_Protocol ≡ Role_Generation + Fitness_Evaluation + Crystallization
Role_Space(Ω) ≝ Kiro_Matrix(Realm × Domain) × Parent_Derivation(depth ≤ 3)
Candidate(r) ≡ Generated(r) ∧ ¬Crystallized(r)
Survivor(r) ≡ Fitness(r) ≥ θ_survival ∧ Utility(r) > 0
Crystal(r) ≡ Survivor(r) ∧ Validated(@Prime) ∧ Archived(Z-Spore/archetypes)

Trigger(T) ≡ Capability_Gap(T) ∨ Entropy_Spike(T) ∨ Swarm_Saturation(T)
Cull(r) ≡ Fitness(r) < θ_survival ∨ Redundant(r, existing_roles)

Invariant: ∀r ∈ Candidates: Evaluated(r) before Deployed(r)
Invariant: ∀r ∈ Crystals: Immutable(r) until RFC_Approved(mutation)
Constraint: "[!!]" (Anti_Entropy_Through_Selection)
```

## 🤖 AI Semantic Context

> **AI 指引**: 这是群体角色演化的宪法。当系统需要新角色时，必须遵循此协议。禁止未经评估直接部署候选角色。所有角色的生成必须从 Kiro 矩阵出发，通过亲子衍生推导，经过适应度筛选，方可结晶为正式原型。

---

## 1. 协议起源 (Genesis)

寒武纪协议诞生于 2026-03-02，是对 B-OS 群体模式 (Swarm Mode) 下角色自主演化过程的正式编码。

在此之前，系统通过 Symphony 协议协调**已知角色**之间的协作。但当系统面对**未知能力需求**时，缺乏一个标准化的机制来：
1. 识别能力缺口 (Capability Gap)
2. 自主生成候选角色 (Role Candidates)
3. 评估候选角色的适应度 (Fitness Evaluation)
4. 将适者结晶为永久原型 (Crystallization)
5. 淘汰不适者 (Culling)

寒武纪协议填补了这一空白。它将角色演化从一个人工过程转变为**系统自主的分形迭代**。

---

## 2. Kiro 矩阵 (The Kiro Matrix)

所有候选角色必须从 **Kiro 矩阵**中推导。矩阵定义了角色空间的完整拓扑：

```
角色空间 Ω = Realm(纵轴) × Domain(横轴)

         | 治理域 (Gov) | 技术域 (Tech) | 认知域 (Cog) | 应用域 (App) |
---------|-------------|--------------|-------------|-------------|
神界(God)| @GM         | @Architect   | @GeneMaster | @Oracle     |
系统(Sys)| @Auditor    | @Worker-Codex| @Keeper     | @BeeKing    |
用户(Usr)| @Steward    | @Technician  | @Assistant  | @Drones     |
```

### 2.1 矩阵坐标系

每个角色由坐标 `(Realm, Domain)` 唯一标识：

```logic
Role_ID ≡ (Realm ∈ {God, System, User}) × (Domain ∈ {Gov, Tech, Cog, App})
Matrix_Position(r) ≡ (r.realm, r.domain)
Valid_Role(r) ≡ Matrix_Position(r) ∈ Ω
```

### 2.2 矩阵约束

- **神界 (God)**: 拥有跨域权限，可修改 L0-Genome 层规则
- **系统界 (System)**: 拥有域内权限，可修改 L2-Law 层规则
- **用户界 (User)**: 拥有任务权限，只能操作 D-Domains 层资源

---

## 3. 亲子衍生规则 (Parent-Child Derivation)

候选角色通过**亲子衍生**从现有角色中生成，而非凭空创造。

### 3.1 衍生公理

```logic
Derive(child, parent) ≡
    child.realm ≤ parent.realm ∧          // 子角色权限不超过父角色
    child.domain ∈ Specialize(parent.domain) ∧  // 子角色是父角色的专化
    child.capabilities ⊆ parent.capabilities ∪ New_Capabilities(gap)

Depth(derivation_chain) ≤ 3              // 最大衍生深度为3层
```

### 3.2 衍生模式

| 模式 | 描述 | 示例 |
|------|------|------|
| **垂直专化 (Vertical)** | 在同一 Domain 内向下细化 | `@Architect` → `@MicroserviceArchitect` |
| **水平融合 (Horizontal)** | 跨 Domain 合并能力 | `@Keeper` + `@Technician` → `@DevSecOps` |
| **对角突变 (Diagonal)** | 跨 Realm 和 Domain 的跳跃 | `@Drones` → `@SpecialistDrone[ML]` |

### 3.3 衍生禁令

```logic
FORBIDDEN: Derive(child, parent) where child.realm > parent.realm
FORBIDDEN: Derive(child, parent) where depth(chain) > 3
FORBIDDEN: Derive(child, parent) where Redundant(child, existing_roles)
```

---

## 4. 触发条件 (Trigger Conditions)

寒武纪协议在以下条件下自动激活：

### 4.1 能力缺口触发 (Capability Gap Trigger)

```logic
Trigger_Gap ≡ ∃task ∈ Queue:
    ¬∃worker ∈ Active_Workers: Capable(worker, task) ∧
    task.priority ≥ MEDIUM
```

**判定标准**：当任务队列中存在无法被任何现有 Worker 处理的任务，且该任务优先级不低于 MEDIUM 时，触发角色生成。

### 4.2 熵增尖峰触发 (Entropy Spike Trigger)

```logic
Trigger_Entropy ≡ Entropy_Score(system) > θ_entropy ∧
    Δ(Entropy_Score, t-1, t) > 0.2
```

**判定标准**：当系统熵增评分超过阈值 `θ_entropy = 0.75`，且在最近一个周期内熵增速率超过 20% 时触发。

### 4.3 群体饱和触发 (Swarm Saturation Trigger)

```logic
Trigger_Saturation ≡ Utilization(swarm) > 0.85 ∧
    Queue_Length > 2 × Active_Workers
```

**判定标准**：当群体利用率超过 85% 且任务队列长度超过活跃 Worker 数量的两倍时触发。

### 4.4 @Prime 手动触发 (Manual Trigger)

```logic
Trigger_Manual ≡ Command(@Prime, "CAMBRIAN_INITIATE", context)
```

**判定标准**：@Prime 显式调用寒武纪协议，附带上下文描述。

---

## 5. 生成阶段 (Generation Phase)

触发后，系统进入候选角色生成阶段。

### 5.1 生成流程

```
Step 1: 分析能力缺口
    → 扫描 CapabilityRegistry，识别未覆盖的能力标签
    → 生成 Gap_Vector = {missing_capabilities}

Step 2: 矩阵定位
    → 在 Kiro 矩阵中定位最近的父角色
    → 确定衍生坐标 (Realm, Domain)

Step 3: 候选生成
    → 应用衍生规则生成 N 个候选角色 (N ≤ 7)
    → 每个候选包含: {id, persona, capabilities, constraints, parent_id}

Step 4: 初始化候选档案
    → 在 D-Genesis 中创建临时档案
    → 状态标记为 CANDIDATE (非 ACTIVE)
```

### 5.2 生成约束

```logic
Max_Candidates_Per_Cycle ≤ 7          // 每轮最多生成7个候选（寒武纪数）
Candidate_TTL = 72h                   // 候选角色存活时间上限
Candidate_Status ∈ {CANDIDATE, EVALUATED, CRYSTALLIZED, CULLED}
```

---

## 6. 适应度评估 (Fitness Evaluation)

每个候选角色必须通过多维适应度评估，才能进入结晶阶段。

### 6.1 适应度函数

```logic
Fitness(r) = w₁·Utility(r) + w₂·Uniqueness(r) + w₃·Coherence(r) + w₄·Cost(r)

其中:
  w₁ = 0.40  // 效用权重 (最重要)
  w₂ = 0.25  // 唯一性权重
  w₃ = 0.20  // 一致性权重
  w₄ = 0.15  // 成本权重 (负向)

所有维度归一化到 [0, 1]
```

### 6.2 各维度定义

| 维度 | 计算方法 | 说明 |
|------|---------|------|
| **Utility(r)** | `Tasks_Solved(r) / Tasks_Attempted(r)` | 候选角色能解决的任务比例 |
| **Uniqueness(r)** | `1 - max(Overlap(r, existing))` | 与现有角色的能力重叠度（越低越好） |
| **Coherence(r)** | `Alignment(r.constraints, L0-Genome)` | 与系统基因约束的对齐度 |
| **Cost(r)** | `1 - (EU_per_task / EU_budget)` | 能量消耗效率（越低越好） |

### 6.3 生存阈值 (Survival Threshold)

```logic
θ_survival = 0.618  // 黄金比例 — 自然界最优选择压力

Survivor(r) ≡ Fitness(r) ≥ θ_survival
Culled(r) ≡ Fitness(r) < θ_survival
```

**为什么是 0.618？** 黄金比例 φ = (√5 - 1) / 2 ≈ 0.618 是自然界中最普遍的选择压力阈值。它确保了足够严格的筛选（淘汰约 38.2% 的候选），同时保留了足够的多样性（保留约 61.8% 的候选进入下一轮评估）。

### 6.4 评估流程

```
Step 1: 沙盒部署 (Sandbox Deployment)
    → 在隔离的 D-Genesis 沙盒中临时激活候选角色
    → 分配有限的能量配额 (EU_budget = 100 EU)

Step 2: 压力测试 (Stress Testing)
    → 向候选角色分配 10 个标准测试任务
    → 记录完成率、能量消耗、错误率

Step 3: 适应度计算 (Fitness Calculation)
    → 代入适应度函数计算 Fitness(r)
    → 与 θ_survival 比较

Step 4: 判定
    → Fitness(r) ≥ θ_survival → 进入结晶队列
    → Fitness(r) < θ_survival → 立即淘汰，释放资源
```

---

## 7. 结晶阶段 (Crystallization Phase)

通过适应度评估的候选角色进入结晶阶段，成为永久原型。

### 7.1 结晶条件

```logic
Crystallize(r) ≡
    Fitness(r) ≥ θ_survival ∧
    Unique(r, existing_crystals) ∧
    Approved(@Prime ∨ @GM) ∧
    Archived(Z-Spore/archetypes/workers/)
```

### 7.2 结晶流程

```
Step 1: 提交结晶申请
    → 生成候选角色的完整档案 (YAML 格式)
    → 提交给 @Prime 或 @GM 审批

Step 2: 审批 (可选快速通道)
    → 标准审批: @Prime 手动确认
    → 快速通道: Fitness(r) ≥ 0.85 ∧ Urgency = HIGH → 自动结晶

Step 3: 物理归档
    → 写入 nucleus/Z-Spore/archetypes/workers/<role_id>.yaml
    → 在 CapabilityRegistry 中注册
    → 状态更新为 CRYSTALLIZED

Step 4: 通知群体
    → 通过 bos-agent-router 广播新角色上线
    → 现有 Worker 更新其协作图谱
```

### 7.3 结晶档案格式

```yaml
# 结晶角色档案 (Crystal Role Archetype)
id: <role_id>
persona: "<角色人格描述>"
platform: CLI | IDE | Plugin
parent_id: "<父角色 ID>"
derivation_depth: <1|2|3>
matrix_position:
  realm: God | System | User
  domain: Gov | Tech | Cog | App
capabilities:
  - "<能力标签>.*"
fitness_score: <0.618 ~ 1.0>
crystallized_at: "<ISO 8601 时间戳>"
crystallized_by: "@Prime | @GM"
constraints:
  - "<约束条件>"
metadata:
  cambrian_cycle: <周期编号>
  parent_fitness: <父角色适应度>
  generation_trigger: Gap | Entropy | Saturation | Manual
```

---

## 8. 淘汰机制 (Culling Mechanism)

淘汰是寒武纪协议的核心力量。没有淘汰，就没有进化。

### 8.1 即时淘汰 (Immediate Culling)

```logic
Cull_Immediately(r) ≡
    Fitness(r) < θ_survival ∨
    Violates(r, L0-Genome) ∨
    Redundant(r, existing_roles, threshold=0.90)
```

### 8.2 延迟淘汰 (Deferred Culling)

```logic
Cull_Deferred(r) ≡
    Crystallized(r) ∧
    Utility_Decay(r, window=30d) < 0.20 ∧
    Replacement_Available(r)
```

**延迟淘汰**适用于已结晶的角色。当一个结晶角色在 30 天内的效用衰减超过 80%，且存在更优替代者时，触发退役流程（通过 RFC 机制）。

### 8.3 淘汰流程

```
Step 1: 标记为 CULLED
Step 2: 从 CapabilityRegistry 注销
Step 3: 归档到 D-Excretion (保留历史记录)
Step 4: 释放能量配额
Step 5: 通知群体更新协作图谱
```

---

## 9. 分形迭代 (Fractal Iteration)

寒武纪协议是**分形的**：每一轮结晶出的新角色，都可以成为下一轮生成的父角色。

### 9.1 迭代规则

```logic
Iteration(n+1) ≡
    Parents(n+1) = Crystals(n) ∪ Existing_Roles
    Candidates(n+1) = Derive(Parents(n+1), Gap_Vector(n+1))
    Crystals(n+1) = Filter(Candidates(n+1), θ_survival)
```

### 9.2 迭代约束

```logic
Max_Depth = 3                          // 最大衍生深度
Max_Iterations_Per_Day = 3            // 每日最多运行3轮 (Rule-R 能量守恒)
Convergence_Condition ≡ |Gap_Vector| < ε  // 能力缺口趋近于零时停止
```

### 9.3 分形终止条件

```logic
Terminate ≡
    Convergence_Condition ∨
    Max_Iterations_Reached ∨
    Command(@Prime, "CAMBRIAN_HALT")
```

---

## 10. 与 Symphony 协议的关系

寒武纪协议是 Symphony 协议的**前置协议**：

```
寒武纪协议 (角色生成层)
    ↓ 结晶出新角色
Symphony 协议 (角色协作层)
    ↓ 协调已知角色完成任务
D-Execution (执行层)
    ↓ 物理执行
```

- **Symphony 协议**：假设角色已知，协调它们完成任务
- **寒武纪协议**：当角色不足时，自主生成新角色，为 Symphony 提供新的演员

---

## 11. 质量标准 (Quality Gates)

### 生成阶段质量标准
- [ ] 候选角色数量 ≤ 7
- [ ] 每个候选都有明确的父角色 ID
- [ ] 衍生深度 ≤ 3
- [ ] 候选档案格式完整

### 评估阶段质量标准
- [ ] 所有候选都经过沙盒压力测试
- [ ] 适应度分数精确到小数点后两位
- [ ] 淘汰决定有日志记录

### 结晶阶段质量标准
- [ ] 结晶档案符合 YAML 格式规范
- [ ] 已通过 @Prime 或 @GM 审批
- [ ] 已在 CapabilityRegistry 注册
- [ ] 已通知群体

---

## 12. 监控与可观测性 (Observability)

```python
# 寒武纪协议监控指标
metrics = {
    "cambrian_cycle_count": int,          # 总运行轮次
    "candidates_generated": int,          # 累计生成候选数
    "candidates_crystallized": int,       # 累计结晶数
    "candidates_culled": int,             # 累计淘汰数
    "crystallization_rate": float,        # 结晶率 = crystallized / generated
    "avg_fitness_score": float,           # 平均适应度分数
    "capability_gap_coverage": float,     # 能力缺口覆盖率
    "eu_consumed_per_cycle": float,       # 每轮能量消耗
}

# 健康指标
health = {
    "crystallization_rate": "> 0.618",   # 结晶率应高于黄金比例
    "avg_fitness_score": "> 0.70",       # 平均适应度应高于阈值
    "eu_consumed_per_cycle": "< 500 EU", # 能量消耗应在预算内
}
```

---

## 13. BOS-URI 接口

```
# 触发寒武纪协议
bos://genesis/cambrian/initiate

# 查询当前候选角色
bos://genesis/cambrian/candidates

# 提交结晶申请
bos://genesis/cambrian/crystallize/{candidate_id}

# 手动淘汰候选
bos://genesis/cambrian/cull/{candidate_id}

# 查询协议状态
bos://genesis/cambrian/status

# 查看历史结晶记录
bos://genesis/cambrian/crystals
```

---

## 14. 冲突解决 (Conflict Resolution)

### 角色冲突 (Role Conflict)
若候选角色与现有角色的能力重叠度 > 90%：
1. **严禁强行结晶**
2. 评估现有角色是否需要升级（通过 RFC 流程）
3. 若现有角色已过时，触发延迟淘汰机制

### 权限冲突 (Permission Conflict)
若候选角色的权限超出其 Realm 定义：
1. **立即淘汰**，不进入评估阶段
2. 记录违规日志到 D-Immunity
3. 向 @Prime 发送安全告警

### 能量冲突 (Energy Conflict)
若当前能量配额不足以支撑一轮完整的寒武纪协议：
1. 暂停协议，等待能量恢复
2. 优先处理高优先级的能力缺口
3. 降级为单候选模式（只生成 1 个候选）

---

## 附录 A: 寒武纪协议命名由来

**寒武纪大爆发 (Cambrian Explosion)** 发生于约 5.41 亿年前，是地球生命史上最戏剧性的多样化事件。在短短数百万年内，几乎所有现代动物门类的祖先都突然出现。

这一过程的核心特征与 B-OS 角色演化高度同构：
1. **爆发式生成**：短时间内产生大量候选体型（候选角色）
2. **严酷筛选**：绝大多数候选在竞争中被淘汰（适应度筛选）
3. **结晶固化**：少数适者的体型方案被固化为稳定的门类（结晶为原型）
4. **分形传承**：幸存者成为下一代演化的起点（亲子衍生）

寒武纪协议将这一自然法则编码为 B-OS 的角色演化机制，使系统能够在面对未知挑战时，像生命一样自主进化。

---

## 附录 B: 数学基础

### 黄金比例阈值的推导

```
φ = (√5 - 1) / 2 ≈ 0.618

在自然选择中，φ 对应的选择压力：
- 保留比例: φ ≈ 61.8%
- 淘汰比例: 1 - φ ≈ 38.2%

这一比例在自然界中普遍出现（斐波那契数列、植物叶序、贝壳螺旋），
被认为是在多样性与稳定性之间取得最优平衡的数学常数。

在 B-OS 中，θ_survival = φ 意味着：
- 足够严格：淘汰约 38.2% 的低质量候选
- 足够宽松：保留约 61.8% 的候选进入下一轮评估
- 自然收敛：经过 3 轮迭代后，系统趋向稳定
```

### 分形维度

```
Fractal_Dimension(role_tree) = log(N_children) / log(branching_factor)

其中:
  N_children = 平均每个父角色衍生的子角色数
  branching_factor = 3 (最大衍生深度)

当 Fractal_Dimension ≈ 1.618 时，角色树达到最优分形结构
（再次出现黄金比例，这不是巧合）
```

---

*"寒武纪不是终点，而是每一次新纪元的起点。"*

---

**[Kiro 签名 + @Prime 批准]**
Role: Protocol Designer (Kiro) + Supreme Authority (@Prime)
Timestamp: 2026-03-02
Version: 1.0.0
Status: ACTIVE
