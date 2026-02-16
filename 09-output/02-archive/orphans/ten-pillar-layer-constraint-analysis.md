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
Type: 'Architectural Analysis'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 🔐 十柱覆盖的层级约束分析 — 从 L-2 到 L1


---

## 摘要

分析在 L-2 (Meta-Vision)、L-1 (Philosophy)、L0 (Heaven/天道)、L1 (Vision) 各个层级上，约束"十柱覆盖"成为 AI 默认思维的可行性和实施方案。

---

## 核心观点

> **"工具" vs "约束"**：
> - 将十柱覆盖放在 AGENTS.md = **工具**（可选使用）
> - 将十柱覆盖放在 L-2/L-1/L0 = **约束**（必须遵守）
> 
> 只有后者才能真正改变 AI 的默认行为模式。

---

## Part I: 各层级约束能力分析

### L-2 (Meta-Vision) — 最高层级约束

**定位**："愿景的愿景"，系统最底层的元框架

**当前 MV 约束**：
```markdown
(MV-1) ∀v ∈ Vision: evolves(v) ∧ ¬(v == fixed_endpoint)
(MV-2) ∀v ∈ Vision: has_metric(v) ∧ has_standard(v)
(MV-3) ∀v ∈ Vision: bounded_by(L0) ∧ ¬violates_ethics(v)
```

**可以添加的约束**：
```markdown
(MV-7) ∀idea ∈ Thought: has_coverage(idea, TenPillar) ∧ complete_coverage(idea)
```

**约束性质**：
- 违反后果：系统级不稳定
- 触发者：@Prime 或 Board
- 约束强度：**🟣 绝对** — 不可违背

---

### L-1 (Philosophy) — 方法论层级约束

**定位**："怎么做"，12维度推理框架

**当前约束**：
- Single Source of Truth
- Formal Summary
- Mappings

**可以添加的约束**：
```markdown
## 13. 系统维度 (System Dimension)

任何想法/需求输入时，必须覆盖以下系统维度：

| 维度 | 覆盖问题 | 约束类型 |
|:---|:---|:---|
| 00-origin | 这个想法的起源是什么？ | 必填 |
| 01-philosophy | 符合什么哲学/原则？ | 必填 |
| 02-heaven | 违反元规则吗？ | 必填 |
| 03-vision | 如何服务愿景？ | 必填 |
| 04-governance | 需要什么流程？ | 条件必填 |
| 05-actors | 谁来执行？ | 条件必填 |
| 06-context | 当前上下文？ | 建议 |
| 07-memory | 需要记住什么？ | 建议 |
| 08-infrastructure | 需要什么基础设施？ | 条件必填 |
| 09-output | 产出是什么？ | 必填 |
| 10-support | 需要什么工具支持？ | 建议 |
```

**约束性质**：
- 违反后果：L-1 框架不一致
- 触发者：任何 L-1 推理
- 约束强度：**🔴 强** — 不遵守 = 不完整推理

---

### L0 (Heaven/天道) — 规则层级约束

**定位**："规则"，元规则、伦理、法律

**当前 Meta-Rules**：
```markdown
Rule-R: 资源约束
Rule-T: 时间约束
Rule-I: 中断优先级
```

**可以添加的约束**：
```markdown
## Rule-S: 思维完整性规则

S1: 任何想法输入必须经过十柱维度检查
S2: 缺少维度覆盖的输出视为"不完整"
S3: 十柱覆盖缺失等同于逻辑缺陷
```

**约束性质**：
- 违反后果：违反元规则
- 触发者：@GM (Guardian)
- 约束强度：**🔴 强** — 元规则级别

---

### L1 (Vision) — 愿景层级约束

**定位**："方向"，使命、愿景、战略

**可以添加的约束**：
在愿景文件中添加：
```markdown
## 十柱覆盖愿景

SharedBrain 的所有想法和需求必须经过完整的十柱维度覆盖分析。
这是系统的基础行为准则，不完整覆盖的方案不予执行。
```

**约束性质**：
- 违反后果：偏离愿景
- 触发者：@Prime, Board
- 约束强度：**🟠 中** — 愿景级别

---

## Part II: 约束层级对比

| 层级 | 约束位置 | 约束强度 | 违反后果 | 实施难度 | 推荐度 |
|:---|:---|:---|:---|:---:|:---:|
| **L-2** | meta-vision.md | 🟣 绝对 | 系统级不稳定 | 高 | ⭐⭐⭐ |
| **L-1** | philosophy/维度.md | 🔴 强 | 推理不完整 | 中 | ⭐⭐⭐⭐⭐ |
| **L0** | meta-rules.md | 🔴 强 | 违反元规则 | 低 | ⭐⭐⭐⭐ |
| **L1** | vision/xxx.md | 🟠 中 | 偏离愿景 | 低 | ⭐⭐⭐ |

---

## Part III: 推荐实施方案

### 方案 A: L-1 为主 + L0 为辅 (推荐)

**核心约束放在 L-1**：
- 在 Philosophy 的12维度中添加第13维度：系统维度
- 定义"十柱覆盖"作为完整推理的必要条件

**辅助约束放在 L0**：
- 添加 Rule-S: 思维完整性规则
- @GM 负责监督执行

**优点**：
- L-1 是方法论层，正好对应"思考方式"
- L0 提供强制执行机制
- 两者互为补充

**实施位置**：
```
L-1: 01-philosophy/维度框架/12维度-扩展.md (新建)
L0: 02-heaven/03-constraint/meta-rules.md (添加 Rule-S)
```

---

### 方案 B: L-2 为核心 + 全层级渗透

**核心约束放在 L-2**：
- 添加 MV-7: 十柱覆盖元规则
- 定义系统级思维完整性标准

**全层级渗透**：
- L-1: 映射 MV-7 到方法论
- L0: 添加 Rule-S 执行
- L1: 愿景声明

**优点**：
- 最高层级约束，最强约束力
- 全层级一致

**缺点**：
- 实施难度高
- 修改 L-2 风险大

---

## Part IV: 实施建议

### 立即可执行 (推荐方案 A)

1. **在 L-1 添加"系统维度"**：
   - 创建 `01-philosophy/维度框架/系统维度.md`
   - 定义十柱覆盖的检查标准

2. **在 L0 添加 Rule-S**：
   - 修改 `02-heaven/03-constraint/meta-rules.md`
   - 添加"思维完整性规则"

### 长期演进 (方案 B)

1. **在 L-2 添加 MV-7**：
   - 修改 `00-origin/01-meta-vision/meta-vision.md`
   - 添加十柱覆盖元规则

---

## Part V: 结论

| 层级 | 能否约束十柱覆盖？ | 约束强度 | 推荐 |
|:---|:---:|:---:|:---:|
| **L-2** | ✅ 可以 | 🟣 绝对 | 可选，风险高 |
| **L-1** | ✅ 可以 | 🔴 强 | **推荐**，风险中 |
| **L0** | ✅ 可以 | 🔴 强 | **推荐**，风险低 |
| **L1** | ✅ 可以 | 🟠 中 | 辅助 |

**最终建议**：
> **在 L-1 (Philosophy) 添加"系统维度"作为第13维度，在 L0 (Meta-Rules) 添加 Rule-S 作为执行保障。**

这样：
1. L-1 定义"什么是完整思维"（方法论）
2. L0 保障"不完整思维不被接受"（规则）
3. 两者结合 = 十柱覆盖成为 AI 的**默认思维模式**

---

## 附录：L-1 扩展维度草案

```markdown
# 第13维度：系统维度 (System Dimension)

## 定义

任何想法/需求输入时，AI 必须覆盖以下十个系统维度：

| 维度 | 核心问题 | 覆盖标准 |
|:---|:---|:---|
| 00-origin | 为什么做？ | 起源明确 |
| 01-philosophy | 符合什么原则？ | 原则一致 |
| 02-heaven | 违反规则吗？ | 合规检查 |
| 03-vision | 如何服务愿景？ | 愿景对齐 |
| 04-governance | 需要什么流程？ | 流程明确 |
| 05-actors | 谁来执行？ | 角色确定 |
| 06-context | 当前状态？ | 上下文清晰 |
| 07-memory | 需要记住什么？ | 记忆定义 |
| 08-infrastructure | 需要什么支持？ | 资源明确 |
| 09-output | 产出是什么？ | 产出定义 |
| 10-support | 需要什么工具？ | 工具准备 |

## 验证

- 覆盖度 = 已回答维度数 / 10
- 完整覆盖 = 覆盖度 >= 80%
- 不完整推理 = 覆盖度 < 80%
```

---

*Analysis by @Worker-OpenCode*
*Date: 2026-02-15*
