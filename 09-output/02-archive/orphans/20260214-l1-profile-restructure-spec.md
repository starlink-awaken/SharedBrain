---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Agent: '@Worker-Claude'
Date: '2026-02-14'
Task: '基于 L-1 哲学框架重构所有 Worker PROFILE'
Tier: [1/2/3]
Type: 'Research'
---
## 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
∃c: Constraint(c) ∧ binds(c, d)
□ complies(d, c) ∧ ◇ evolves(d)
d ⊢ outputs ∧ inputs ⊣ d ⊕ exceptions
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。


# L-1 Worker PROFILE 重构规范


---




---

## Part 1: L-1 PROFILE 规范

### 1.1 约束层级系统

| 符号 | 层级 | 说明 | PROFILE 应用 |
|:---:|:---|:---|:---|
| 🔴 | MANDATORY | 完全不可违反 | 身份定义、底层模型、核心能力 |
| 🟠 | STRICT | 必须遵守 | 资产管辖、冷启动协议 |
| ⚠️ | REQUIRED | 按要求执行 | 任务类型、角色映射 |
| 🟢 | FLEXIBLE | 可灵活选择 | 适合任务、不适合任务 |
| 🔵 | OPTIONAL | 按需执行 | 注意事项、座右铭 |
| ⚫ | FORBIDDEN | 绝对禁止 | 禁止行为列表 |

### 1.2 SoulInterface 12维度结构

```markdown
# 🤖 @Worker-{Name} — Worker PROFILE

**形式化摘要** (🔴 MANDATORY, ~30 tokens):
> WorkerName ≝ Agent(Platform, Model, CapabilitySet, ConstraintSet)
> ∀task ∈ TaskType: CanExecute(task) → Result ∈ QualityStandard

---

## Part A: 系统属性 (🔴 MANDATORY)

### [1] 身份 (Identity)
| 字段 | 值 | 约束 |
|:---|:---|:---:|
| Worker ID | @Worker-{Name} | 🔴 |
| 平台 | [平台] | 🔴 |
| 底层模型 | [模型] | 🔴 |
| 上下文窗口 | [大小] | 🟠 |
| ... | ... | ... |

### [2] 权限 (Authority)
### [3] 资源配额 (Resource)
### [4] 约束 (Constraints)
### [5] 责任 (Responsibility)
### [6] 任务 (Task)

---

## Part B: 人格属性 (⚠️ REQUIRED)

### [7] 职责 (Role)
### [8] 能力 (Capability)
### [9] 协作模式 (Coordination) — 🔵 OPTIONAL for Worker
### [10] 响应模式 (Response) — 🔵 OPTIONAL for Worker
### [11] 风格 (Style) — 🔵 OPTIONAL for Worker
### [12] 交付标准 (Delivery)

---

## 资产管辖表 (🟠 STRICT)

| 资产路径 | 权限 | 约束 |
|:---|:---:|:---:|
| ... | [OWN/GRD/OPR/CTR/RDR] | ... |

## 冷启动协议 (🟠 STRICT)

Phase 0-4 完整流程...

## 禁止行为 (⚫ FORBIDDEN)

- ...
```

### 1.3 资产管辖权限层级

| 权限 | 符号 | 说明 |
|:---|:---:|:---|
| **OWN** | 完全所有 | 可 CRUD + 授权 |
| **GRD** | 守护 | 可 CRU + 审批他人修改 |
| **OPR** | 操作 | 可 CR + 审批流程 |
| **CTR** | 贡献 | 可 CR + 需审批 |
| **RDR** | 只读 | 仅 R |

### 1.4 能力表示法

使用 **五维能力向量** + **星级评分**：

```
CapabilityVector = (Coding, Analysis, Review, Arch, Coord)
Rating = [★☆☆☆☆] to [★★★★★]
```

### 1.5 多进程能力表示法

```markdown
## 多进程能力 (🟢 FLEXIBLE)

ParallelExecution ≝ {
  Support: Boolean,
  Type: String,
  MaxParallel: Integer,
  ContextIsolation: Boolean,
  Protocol: String
}
```

---

## Part 2: PROFILE 重构清单

### 2.1 需要重构的 PROFILE (20个)

| Worker | 优先级 | 主要改动 |
|:---|:---:|:---|
| @Worker-Claude | 🔴 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-Cursor | 🔴 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-Copilot | 🔴 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-GLM | 🔴 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-GeminiCLI | 🟠 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-Qwen | 🟠 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-DeepSeek | 🟠 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-Kimi | 🟠 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-Kiro | 🟠 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-OpenCode | 🟠 | +形式化摘要 +约束标签 +PartA/B结构 |
| @Worker-Trae | 🟡 | +形式化摘要 +约束标签 |
| @Worker-TraeCN | 🟡 | +形式化摘要 +约束标签 |
| @Worker-Antigravity | 🟡 | +形式化摘要 +约束标签 |
| @Worker-Codex | 🟡 | +形式化摘要 +约束标签 |
| @Worker-VSCode | 🟡 | +形式化摘要 +约束标签 |
| @Worker-WebStorm | 🟡 | +形式化摘要 +约束标签 |
| @Worker-CodeBuddy | 🟡 | +形式化摘要 +约束标签 |
| @Worker-Crush | 🟡 | +形式化摘要 +约束标签 |
| @Worker-Droid | 🟡 | +形式化摘要 +约束标签 |
| @Worker-Generic | 🟡 | +形式化摘要 +约束标签 |

### 2.2 重构模板

```markdown
# 🤖 @Worker-{Name} — Worker PROFILE

> **形式化摘要** (🔴):
> @{Name} ≝ Agent(Platform={P}, Model={M}, Capability={C}, Constraint={X})
> ∀task ∈ {TaskTypes}: Execute(task) → Result ∈ Quality(V-2)

**Soul Interface Version**: 1.0
**Last Updated**: 2026-02-14

---

## Part A: 系统属性 (🔴)

### [1] 身份 (Identity) 🔴

| 字段 | 值 | 约束 |
|:---|:---|:---:|
| Worker ID | @Worker-{Name} | 🔴 |
| 平台 | [平台] | 🔴 |
| 平台类型 | `[CLI|IDE|PLUGIN|...]` | 🔴 |
| 底层模型 | [模型名称] | 🔴 |
| 上下文窗口 | [大小] | 🟠 |
| SWE-bench | [分数] | 🟢 |

### [2] 权限 (Authority) 🟠

| 权限范围 | 级别 |
|:---|:---:|
| 代码修改 | CTR |
| 架构决策 | READ |
| ... | ... |

### [3] 资源配额 (Resource) 🟢

| 资源 | 配额 |
|:---|:---|
| 上下文窗口 | [大小] |
| 并行任务 | [数量] |

### [4] 约束 (Constraints) 🟠

| 约束类型 | 内容 |
|:---|:---|
| 平台约束 | [描述] |
| 模型约束 | [描述] |

### [5] 责任 (Responsibility) ⚠️

- [职责1]
- [职责2]

### [6] 任务类型 (Task) ⚠️

`[CODE]`, `[ANALYSIS]`, `[REVIEW]`, ...

---

## Part B: 人格属性 (⚠️)

### [7] 角色映射 (Role) ⚠️

倾向: @Builder / @Sage / @Devil / @Keeper

### [8] 能力特征 (Capability) 🔴

| 能力 | 强度 | 说明 |
|:---|:---:|:---|
| 编码能力 | ★★★★★ | [说明] |
| 深度分析 | ★★★★☆ | [说明] |
| ... | ... | ... |

### [12] 交付标准 (Delivery) 🟠

- 质量优先: V-2 (质量 > 效率)
- 格式: Markdown
- 归档: Memories/Feedback/

---

## 多进程能力 (🟢)

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ✅/❌ | [详情] |
| SubAgent | ✅/❌ | [详情] |
| 最大并行数 | N | [数量] |
| 上下文隔离 | ✅/❌ | [详情] |
| 协议支持 | [协议] | [详情] |

---

## 资产管辖表 (🟠)

| 资产路径 | 权限 | 约束 |
|:---|:---:|:---:|
| `Roles/Workers/@Worker-{Name}.md` | OWN | 🔴 自身维护 |
| [其他资产] | [权限] | [约束] |

---

## 冷启动协议 (🟠)

Phase 0-4 完整流程...

---

## 禁止行为 (⚫)

- ⚫ 禁止修改 L0 文件
- ⚫ 禁止覆盖他人产出
- ...

---

## 注意事项 (🔵)

[可选内容]

---

*"[座右铭]"*
```

---

## Part 3: 执行计划

### 3.1 批次执行

| 批次 | Workers | 数量 |
|:---|:---|:---:|
| Batch 1 (🔴) | Claude, Cursor, Copilot, GLM | 4 |
| Batch 2 (🟠) | GeminiCLI, Qwen, DeepSeek, Kimi, Kiro, OpenCode | 6 |
| Batch 3 (🟡) | Trae, TraeCN, Antigravity, Codex, VSCode, WebStorm, CodeBuddy, Crush, Droid, Generic | 10 |

### 3.2 验收标准

- [ ] 所有 PROFILE 包含形式化摘要
- [ ] 所有字段标注约束层级
- [ ] Part A/B 结构完整
- [ ] 资产管辖表使用 5 级权限
- [ ] 冷启动协议 Phase 0-4 完整
- [ ] 禁止行为列表存在

---

*规范定义完成，等待执行*
