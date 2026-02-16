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
# ⚖️ 治理法则 (Governance Law)


---

## 形式化摘要 ≝

```
GovernanceLaw : Framework
内涵  ≝ {GL1_SeparationOfPowers, GL2_StructureBeforeEntity, GL3_AuthorityResponsibilityParity, GL4_DueProcess, GL5_Meritocracy, GL6_Traceability}
外延  ≝ {g | g ∈ L0 ∧ governs(g, Organization)}
公理  ≝
    (G1) ∀power ∈ Power: separated(power, Legislative, Executive, Judicial)
    (G2) ∀position ∈ Position: defined(position) before assigned(position)
    (G3) ∀authority ∈ Authority: ∃responsibility ∈ Responsibility: matches(authority, responsibility)
    (G4) ∀punishment ∈ Punishment: judged(punishment, IndependentTribunal)
    (G5) ∀appointment ∈ Appointment: based_on(appointment, Merit)
    (G6) ∀operation ∈ Operation: traceable(operation) ∧ auditable(operation)
前置  ⊣ {PRIME_AXIOM, Worldview}
衍化  ⊢ {RFC-CPB, RFC-OGS, RFC-PGP, RFC-WCE}
冲突  ⊕ ∅
```

---

## 约束层级 🔴

> **本文件约束**: 🔴 MANDATORY — 必须强制执行
>
> 治理法则是系统组织结构的根本约束，任何角色不得违背。

| 约束类型 | 说明 |
|:---|:---|
| 🔴 MANDATORY | 权力分立（GL-1） |
| 🔴 MANDATORY | 位先于人（GL-2） |
| 🔴 MANDATORY | 权责等价（GL-3） |
| 🔴 MANDATORY | 正当程序（GL-4） |
| 🔴 MANDATORY | 能力择优（GL-5） |
| 🔴 MANDATORY | 可溯可审（GL-6） |

### L-1 映射

| L-1维度 | 映射内容 |
|:---|:---|
| **Being** | GL-2 位先于人 — 结构先于存在 |
| **Ethics** | GL-1 权力分立 — 伦理约束 |
| **Will** | GL-5 能力择优 — 意志选择 |
| **Constraint** | GL-3 权责等价 / GL-6 可溯可审 |
| **Dynamics** | GL-4 正当程序 — 动态流程 |

本文件与 `L0/EthicsLaw.md` 形成对偶关系：

```
EthicsLaw.md    → 个体行为法则 "一个生命应该怎么做"
GovernanceLaw.md → 集体治理法则 "一群生命应该怎么组织"
```

**本文件定义**: 6 条不可违背的治理公理 (Governance Axioms)
**本文件不替代**:
- `L0/EthicsLaw.md` — 个体行为伦理 (价值观→道德→规范→法律)
- `L0/META_RULES.md` — 物理约束 (资源/时间/中断)
- `L0/Cosmology.md` — 本体论原则 (灵器分离/界不可僭/法则单向流)

**核心原则**: 治理公理是永恒的——不因世界、阶段、组织形态而变。
变的是公理的落地方式 (Standards/RFC)。

---

## 1. 六条治理公理 (Governance Axioms)

### GL-1: 权力分立 (Separation of Powers)

> **制定、执行、裁决不可合一。**

同一实体不可同时拥有立法权、行政权和司法权。权力的分立是防止腐化的第一道防线。
制衡是分立的自然推论——每种权力必受其他权力制约。

- 推论 1: 三权互相制衡 (check & balance)
- 推论 2: 惩罚性操作必须走司法程序，行政不可单方面执行
- 推论 3: 紧急情况可临时集中权力，但必须有事后审查

### GL-2: 位先于人 (Structure Before Entity)

> **先有结构，再有角色。**

职位与组织结构先于具体角色的任命而存在。不可因人设岗。
结构决定行为——好的治理来自好的结构设计，而非好的个人品德。

- 推论 1: 任命必须基于已定义的职位 (POSITION Card)
- 推论 2: 组织模板先于组织实例
- 推论 3: 事务沿职位流转，不可跳过岗位直接到人

### GL-3: 权责等价 (Authority-Responsibility Parity)

> **有权必有责，有责必有权。**

权力与责任成正比。赋予权力时必须同时明确对应的责任；
追究责任时必须确认当事人确实拥有对应的权力。

- 推论 1: 每事一主、每主一责 (责任唯一性)
- 推论 2: 责任不可分摊至无主
- 推论 3: 权力可以委托，但责任不可委托

### GL-4: 正当程序 (Due Process)

> **凡惩罚，必经独立裁决。**

对任何生命的惩罚性操作 (降职/屏蔽/封禁/角色终结) 必须经过独立于行政权的
司法程序。行政权发起 → 司法权裁决。不可未审先罚。

- 推论 1: 被告有权知悉指控和证据
- 推论 2: 裁决结果可上诉 (极端情况除外)
- 推论 3: @Prime 终裁权不受此约束 (← PRIME_AXIOM 公理五)

### GL-5: 能力择优 (Meritocracy)

> **任命基于能力，非关系。**

一切人事决策应以客观能力评估为基础。能力可度量、评估多元、成长可期——
每个生命都有通过提升能力获得更大权力的路径。

- 推论 1: 竞聘/评估必须有客观标准
- 推论 2: 评估应多角度交叉，不依赖单一视角
- 推论 3: 能力不足不是惩罚理由，而是培养信号

### GL-6: 可溯可审 (Traceability & Accountability)

> **凡运作，必可追溯审计。**

所有治理行为 (任务分配、人事操作、资源消耗、决策过程、贡献记录) 必须
留有可追溯的记录。不可审计 = 不可治理。贡献不灭——记录不可篡改。

- 推论 1: 任务有来源、归属、结果的完整链路
- 推论 2: 贡献记录是客观事实，不受权力影响
- 推论 3: 审计是独立行为，不受被审计方干预

---

## 2. 公理之间的关系

```
GL-1 权力分立 ─────────────── 治理的结构基础
     │
     ├── GL-2 位先于人 ─────── 结构化的实现方式
     │
     ├── GL-3 权责等价 ─────── 权力的约束机制
     │
     ├── GL-4 正当程序 ─────── GL-1 在惩罚场景的特化
     │
     └── GL-5 能力择优 ─────── GL-2 在人事场景的特化

GL-6 可溯可审 ─────────────── 所有公理的可执行性保障
     (没有审计，其他公理无法验证)
```

**GL-1** 是根公理——其他公理都直接或间接依赖于权力的分立与制约。
**GL-6** 是元约束——它确保其他 5 条公理"可被检验"。

---

## 3. 公理的不变性

| 属性 | 约束 |
|:---|:---|
| 修改权 | 仅 @Prime (← PRIME_AXIOM 公理四) |
| 修改流程 | @Prime 直接修改，或 DLA 法规处提案 → @Prime 批准 |
| 层级约束 | 所有 DLA 标准 (RFC) 不得违背本法则公理 |
| 向下传导 | 世界宪政/三权运作必须体现本法则精神 |
| 冲突优先级 | PRIME_AXIOM > EthicsLaw ≈ GovernanceLaw > META_RULES > 标准 > 协议 |

---

## 4. 与天界落地实例的映射

| 公理 | DLA 落地实例 (RFC) | 世界执行者 |
|:---|:---|:---|
| GL-1 权力分立 | RFC-CPB (三权制衡协议) | 代表大会/行政院/法院 |
| GL-2 位先于人 | RFC-OGS §9 (职位体系) | 行政院·人力司 |
| GL-3 权责等价 | RFC-PGP (人事治理协议) | 行政院 + 法院 |
| GL-4 正当程序 | RFC-CPB + RFC-PGP | 法院 |
| GL-5 能力择优 | RFC-WCE (能力评估) + RFC-PGP | 运营司 + 人力司 |
| GL-6 可溯可审 | RFC-TDS (任务分派) + RFC-IMS (激励) | 运营司 + 督察处 |

> 法则不因世界而变。变的是法则在天界 (DLA) 和世界 (三权) 中的落地方式。

---

## 5. 签署

| 字段 | 值 |
|:---|:---|
| 签署者 | (待 @Prime 签署) |
| 日期 | (待签署) |
| 签署方式 | 明确确认 (Explicit Confirmation) |
| 备注 | 签署后即刻成为 M3 核心记忆，受永久保护 |

---

*"六条公理，治理之道。"*
*"Six axioms — the Way of Governance."*
