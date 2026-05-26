---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-26
Updated: '2026-05-26'
Layer: L2
Domain: product-strategy
Summary: Design for reducing overlap between troubleshooting diagnostics guidance and the canonical operator runbook.
---

# SharedBrain Operations Troubleshooting and Runbook Split Design

## 🗺️ 位置与职责

本设计定义 operations docs 下一轮减法：继续收窄 `docs/03-operations/` 内部的相邻 surface 边界，重点处理：

- `docs/03-operations/troubleshooting.md`
- `docs/03-operations/runbook.md`

目标不是重写 incident policy，也不是扩展 observability model，而是把：

- `troubleshooting.md` 压回 **diagnosis / triage / evidence-routing page**
- `runbook.md` 保持 **canonical executable operator procedure**

`docs/03-operations/monitoring.md` 和 `docs/03-operations/README.md` 只在 handoff 需要时做最小补充，不作为本轮主改面。

## 📁 路由表

- ops router：`../../../docs/03-operations/README.md`
- troubleshooting guide：`../../../docs/03-operations/troubleshooting.md`
- canonical runbook：`../../../docs/03-operations/runbook.md`
- monitoring guide：`../../../docs/03-operations/monitoring.md`
- governance workflow：`../../../docs/03-operations/ops-governance-workflow.md`

## ✍️ 操作规范

- 本轮主改 `troubleshooting.md`，`runbook.md` 仅做必要边界补强。
- `troubleshooting.md` 保留 diagnosis / evidence / narrowing / routing 语义，不再与 runbook 争夺 remediation ownership。
- `runbook.md` 保留可执行恢复、continuity、restart 与 acceptance evidence ownership，不回收 diagnosis 流程。
- 不借本轮顺手重写 `monitoring.md`、`README.md` 或 ecosystem packet，除非为了保持 handoff 一致必须小修。

## 🔗 依赖关系

- 依赖 `docs/03-operations/runbook.md` 已收敛为 canonical executable path
- 依赖 `docs/03-operations/ops-governance-workflow.md` 已收敛为 governance closure page
- 依赖 `tests/unit/test_public_docs_quality.py`

## 1. Problem

在 `workflow.md ↔ runbook.md` 已经压清之后，ops docs 的下一层重叠主要出现在：

1. `troubleshooting.md` 仍然同时承载：
   - diagnosis flow / information gathering
   - solution blocks / restart commands / fix-path guidance
2. `runbook.md` 已经承载：
   - canonical executable recovery steps
   - continuity chain / failure modes
   - CLI-first acceptance evidence

结果是：

- 读者在“先定位问题”与“开始执行恢复步骤”之间没有清晰边界
- troubleshooting 页容易漂成第二份 runbook
- runbook 的 procedure ownership 虽然已经更清楚，但仍会被 troubleshooting 里的解决方案段落稀释

## 2. Scope assumption

用户已明确选择：

> **troubleshooting_runbook_first**

也就是：

- 先做 `troubleshooting.md` ↔ `runbook.md`
- `monitoring.md` 暂不作为主改面
- `README.md` 只在需要时做微调

## 3. Approaches considered

### Approach A — troubleshooting owns diagnosis; runbook owns procedure (**recommended**)

- `troubleshooting.md` 收敛为 diagnosis / triage / evidence-routing page
- `runbook.md` 保留 executable procedure ownership

**优点：**

- 与刚完成的 workflow/runbook split 保持一致
- 让 operator path 从“定位”到“执行”有明确切换点
- 最符合减法目标，不需要重开更大范围的 ops router 改写

**缺点：**

- 需要收掉 troubleshooting 中一部分旧式 remediation 段落

### Approach B — troubleshooting keeps diagnosis + solution dual role, only trim wording

- 保留 troubleshooting 的双角色
- 只删除最明显的重复句子

**优点：**

- 改动小

**缺点：**

- 仍然不能清晰回答“我现在该留在排查页还是跳去执行页”

### Approach C — troubleshooting becomes symptom index only

- 将大部分内容 handoff 到 runbook / monitoring / health-check
- 自身保留非常轻的 symptom index

**优点：**

- 边界最纯

**缺点：**

- 收缩过猛，可能连仍有价值的 diagnosis methodology 一起损失

## 4. Design decision

采用 **Approach A**。

本轮的核心不是继续减少页面数量，而是减少 **diagnosis-layer / procedure-layer** 职责漂移：

- `troubleshooting.md` 只回答：**“我该怎么定位、收集证据、判断该跳去哪个 canonical page？”**
- `runbook.md` 只回答：**“一旦进入恢复/连续性动作，现在该执行什么步骤和命令？”**

## 5. Target responsibility split

### 5.1 `docs/03-operations/troubleshooting.md`

主问题：

> 当 operator 遇到症状或异常时，应该按什么顺序诊断、收集什么证据、怎样缩小问题范围？

保留内容：

- diagnosis flow
- information gathering checklist
- symptom classification / scope narrowing
- reproduction / root-cause-oriented guidance
- 对 `runbook.md`、`monitoring.md`、`health-check.md`、`ops-governance-workflow.md` 的 handoff

应弱化/移出：

- 与 canonical runbook 平行的大段 remediation / restart / fix commands
- 把自己写成主执行入口的解决方案区块
- 明显偏旧环境或旧产品语境的 `docker compose` / `harness-core` canonical fix-path narrative

### 5.2 `docs/03-operations/runbook.md`

主问题：

> 当 operator 已经完成定位并进入执行阶段时，应该执行哪些具体恢复/连续性命令与验收步骤？

保留内容：

- backup / restore / restart / rollout / continuity procedure
- continuity failure modes
- CLI-first observability acceptance
- governance closure handoff

应补强：

- 如有必要，在入口或 observability/procedure 边界处补一句：
  - diagnosis / symptom narrowing 先看 `troubleshooting.md`
  - 一旦进入恢复动作，回到 runbook

不应吸收：

- symptom triage methodology ownership
- generalized diagnosis checklist ownership

### 5.3 `docs/03-operations/monitoring.md`

默认策略：

- 本轮不主改
- 仅在 troubleshooting handoff 需要更清楚的 observability pointer 时，做最小文字桥接

## 6. Editing strategy

本轮只做三类动作：

1. **troubleshooting 去 procedure ownership**
   - 把 troubleshooting 页从“诊断 + 主修复手册”收回为 diagnosis / triage page。
2. **runbook 视需要补 diagnosis handoff**
   - 让读者知道：定位问题先去 troubleshooting，执行恢复步骤回 runbook。
3. **补 focused guardrails**
   - 新增专门的 troubleshooting/runbook boundary test
   - 只在现有 public-docs guard 真正冻结了旧 troubleshooting 行为时做最小调整

## 7. Non-goals

- 不重写 `docs/03-operations/monitoring.md`
- 不重写 `docs/03-operations/README.md`
- 不重写 ecosystem packet 或 workflow packet
- 不统一清理全部旧 `docker compose` / `harness-core` 语句到整个 ops 目录
- 不借机做 broad ops information architecture reshuffle

## 8. Success criteria

本轮完成后，读者应能快速回答：

1. 我现在是在 **diagnose / narrow / collect evidence**，还是已经进入 **execute / recover / validate**？
2. 如果还在定位，为什么应该留在 `troubleshooting.md`
3. 如果要执行恢复动作，为什么应该直接跳到 `runbook.md`

同时应满足：

- `troubleshooting.md` 继续保留 diagnosis value，而不是被削成空壳
- `runbook.md` 继续保持 canonical operator procedure 身份
- 读者不会再把 troubleshooting 当作和 runbook 平行的主操作手册

## 9. Validation

应新增 focused guard：

- `tests/unit/test_operations_troubleshooting_runbook_boundaries.py`

建议守卫职责：

1. troubleshooting 必须保留 diagnosis / evidence / narrowing 语义
2. troubleshooting 不再保留 canonical remediation ownership
3. runbook 必须继续保留 executable procedure ownership

应复用的现有守卫：

- `tests/unit/test_public_docs_quality.py`
- `context_compiler --validate` for touched docs
- `tests/unit/test_docs_role_entry_routing.py`（仅当 router wording 发生变动）

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-26-operations-troubleshooting-runbook-split-design.md
```

## 📚 文档位置

- spec：本文件
- target surface：`docs/03-operations/troubleshooting.md`
- target surface：`docs/03-operations/runbook.md`
- possible minor touch：`docs/03-operations/monitoring.md`

## 🔄 如何更新本文件

- 如果后续发现 `monitoring.md` 也必须一起进入主改范围，先更新 scope assumption 与 non-goals
- 如果决定保留 troubleshooting 中部分 solution blocks，必须在 design decision 中明确它们是 diagnosis aids 还是 executable ownership
- 修改后重新执行 `context_compiler --validate`
