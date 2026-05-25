---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-25
Updated: '2026-05-25'
Layer: L2
Domain: product-strategy
Summary: Design for reducing route-layer overlap between the operations governance workflow and the canonical runbook.
---

# SharedBrain Operations Workflow and Runbook Split Design

## 🗺️ 位置与职责

本设计定义 operations docs 下一轮减法：继续收窄 `docs/03-operations/` 内部的相邻 surface 边界，重点处理：

- `docs/03-operations/ops-governance-workflow.md`
- `docs/03-operations/runbook.md`

本轮的目标不是重写 incident policy，也不是改 continuity contract，而是把：

- `runbook.md` 压回 **canonical executable operator procedure**
- `ops-governance-workflow.md` 压回 **governance closure / evidence / approval / done-criteria page**

`docs/03-operations/README.md` 只在必须补 handoff 时做小幅 router-level wording 调整。

## 📁 路由表

- ops router：`../../../docs/03-operations/README.md`
- canonical runbook：`../../../docs/03-operations/runbook.md`
- governance workflow：`../../../docs/03-operations/ops-governance-workflow.md`
- compatibility workflow route：`../../../docs/40-operations/47-ops-governance-workflow.md`
- compatibility runbook route：`../../../docs/40-operations/46-runbook.md`

## ✍️ 操作规范

- 本轮主改 `ops-governance-workflow.md` 与 `runbook.md`；`README.md` 仅在 handoff 不够清楚时微调。
- `runbook.md` 保留所有可执行恢复/连续性/命令链 ownership，不吸收审批闭环语义。
- `ops-governance-workflow.md` 保留治理闭环、证据要求、审批问题、完成标准，不再与 runbook 争夺 executable path ownership。
- continuity contract、compatibility routes、truth JSON 不作为本轮改动目标，除非为了保持文档链接一致必须小修。

## 🔗 依赖关系

- 依赖 `docs/03-operations/README.md` 已经完成 router-first 收窄
- 依赖 `docs/03-operations/runbook.md` 已承载 continuity / observability / executable procedure truth
- 依赖 `tests/unit/test_public_docs_quality.py`
- 依赖 `tests/unit/test_docs_role_entry_routing.py`（若 README handoff wording 需要微调）

## 1. Problem

在上一轮 `README.md` router-first 收敛之后，ops 文档的主要重叠已下沉到下一层：

1. `ops-governance-workflow.md` 仍然同时承载：
   - governance closure / artifact expectations
   - executable command chain / remediation path
2. `runbook.md` 也承载：
   - executable recovery steps
   - continuity chain / failure modes
   - CLI-first observability path

结果是：

- operator 想执行真实恢复/回滚路径时，会在 workflow 与 runbook 之间犹豫
- workflow 页容易漂成第二份 runbook
- runbook 的 canonical operator procedure 身份不够单一清晰

## 2. Scope assumption

用户已明确选择：

> **workflow_runbook_split**

也就是：

- 主打 `ops-governance-workflow.md` ↔ `runbook.md` 边界收敛
- `README.md` 只做必要 handoff 微调
- 不重新打开 ecosystem packet 或 federation packet

## 3. Approaches considered

### Approach A — runbook owns executable operations; workflow owns governance closure (**recommended**)

- `runbook.md` 继续拥有 incident/recovery/continuity 的可执行步骤与命令
- `ops-governance-workflow.md` 收敛为 intake → evidence → approval → closure 的治理闭环页

**优点：**

- 与当前 `README.md` 的 router shape 一致
- 可执行步骤只剩一个 canonical page
- workflow 页的角色更清楚，避免“第二份 runbook”

**缺点：**

- 需要调整当前 public-docs guard 中对 workflow executable chain 的冻结断言

### Approach B — workflow owns the full incident path; runbook becomes a procedure appendix

- workflow 保留 end-to-end incident path 与命令链
- runbook 退成深度程序附录

**优点：**

- 所有 incident narrative 看上去更集中

**缺点：**

- 与当前“runbook 是 canonical operator procedure”的读者预期冲突
- 需要更大范围改 README / compat routing / tests

### Approach C — keep both broad and only trim wording overlap

- 两页都继续广泛承载内容
- 只移除最明显的重复句子

**优点：**

- 改动最小

**缺点：**

- 不能真正解决“去哪执行真实 operator path”的歧义

## 4. Design decision

采用 **Approach A**。

本轮的核心不是减少页面数量，而是减少 **workflow-layer / procedure-layer** 职责漂移：

- `runbook.md` 只回答：**“现在该执行什么步骤和命令？”**
- `ops-governance-workflow.md` 只回答：**“执行路径开始之后，需要补齐哪些治理闭环与收尾产物？”**

## 5. Target responsibility split

### 5.1 `docs/03-operations/runbook.md`

主问题：

> on-call / operator 在 incident、restore、continuity drill、restart 时，应该执行哪些具体步骤与命令？

保留内容：

- backup / restore / backup-failure / rollout / restart procedure
- live CLI observability surfaces
- continuity chain
- continuity failure modes
- observability acceptance / CLI-first evidence language

应补强：

- 在 incident / continuity 主路径附近明确一句：
  - governance approval
  - evidence filing
  - post-incident closure
  应回到 `ops-governance-workflow.md`

不应吸收：

- approval question ownership
- artifact closure semantics
- workflow done criteria ownership

### 5.2 `docs/03-operations/ops-governance-workflow.md`

主问题：

> incident/change 已进入执行路径后，需要沉淀哪些证据、审批判断、责任归档与完成标准？

保留内容：

- intake / classify framing
- step-to-artifact expectations
- ecosystem approval questions
- done criteria / closure criteria
- canonical vs compatibility routing说明

应弱化/移出：

- 作为“主执行入口”的 command-chain narrative
- 与 runbook 重复的 remediation / rollback executable steps

明确设计决定：

- 当前 `## 4) Executable command chain (copy/paste baseline)` 不再继续充当 canonical execution ownership 的证据。
- 本轮将它改成 **workflow handoff / evidence-capture baseline**，并在 Step 3 明确：
  - remediation / rollback execution 走 `runbook.md`
  - workflow 负责记录与闭环，而不是重复主命令链

### 5.3 `docs/03-operations/README.md`

主问题：

> operator/SRE 从运维入口进入时，如何一眼区分 runbook 与 workflow？

默认策略：

- 不做大改
- 仅在 workflow / runbook split 落地后，如果 router 语义仍不够清楚，再加一句或一行表格说明：
  - `runbook.md` = operator procedure
  - `ops-governance-workflow.md` = governance closure

## 6. Editing strategy

本轮只做三类动作：

1. **workflow 去 executable 主链 ownership**
   - 把 workflow 页从“第二份 runbook”收回为治理闭环页。
2. **runbook 明确 closure handoff**
   - 在 runbook 中明确：治理审批、证据归档、post-incident closure 回 workflow。
3. **补 focused guardrails，并同步更新旧 guard**
   - 新增专门的 workflow/runbook boundary test
   - 调整 `tests/unit/test_public_docs_quality.py` 中冻结 workflow executable chain 的旧断言，使其改为冻结 handoff / closure semantics，而不是冻结重复命令链

## 7. Non-goals

- 不重写 `docs/03-operations/ecosystem-productization-profile.md`
- 不重写 `docs/03-operations/ecosystem-governance-readiness.md`
- 不重写 `docs/03-operations/ecosystem-rollback-runbook.md`
- 不改 continuity contract JSON 的步骤、failure modes 或 entrypoints
- 不做 broad README / monitoring / troubleshooting reshuffle

## 8. Success criteria

本轮完成后，读者应能快速回答：

1. 我现在要执行恢复/回滚/连续性命令时，为什么应该直接看 `runbook.md`
2. 我现在要补审批、证据、治理收尾时，为什么应该直接看 `ops-governance-workflow.md`

同时应满足：

- `runbook.md` 继续保持 canonical executable operator procedure 身份
- `ops-governance-workflow.md` 继续保持 governance closure / evidence / approval truth
- `README.md` 仍然只是 router，不长出新的流程说明层

## 9. Validation

应新增 focused guard：

- `tests/unit/test_operations_workflow_runbook_boundaries.py`

建议守卫职责：

1. workflow 必须把 executable remediation / rollback path handoff 给 runbook
2. workflow 必须保留 approval questions / artifact expectations / done criteria
3. runbook 必须保留 continuity chain / failure modes / executable procedure ownership

应复用/调整的现有守卫：

- `tests/unit/test_public_docs_quality.py`
  - 需要将当前冻结 `Executable command chain (copy/paste baseline)` 的断言改为新边界语义
- `tests/unit/test_docs_role_entry_routing.py`
  - 如果 README handoff wording 发生变动
- `context_compiler --validate` for touched docs

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-25-operations-workflow-runbook-split-design.md
```

## 📚 文档位置

- spec：本文件
- target surface：`docs/03-operations/ops-governance-workflow.md`
- target surface：`docs/03-operations/runbook.md`
- possible router touch：`docs/03-operations/README.md`

## 🔄 如何更新本文件

- 如果后续发现 README 需要超出微调范围的改动，先更新 scope assumption 与 non-goals
- 如果决定保留 workflow 中部分命令链，必须在 design decision 中明确它是 evidence-capture 还是 execution ownership
- 修改后重新执行 `context_compiler --validate`
