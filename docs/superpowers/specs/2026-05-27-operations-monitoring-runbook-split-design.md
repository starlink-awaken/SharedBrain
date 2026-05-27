---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-27
Updated: '2026-05-27'
Layer: L2
Domain: product-strategy
Summary: Design for reducing overlap between monitoring observability surfaces and the canonical operator runbook.
---

# SharedBrain Operations Monitoring and Runbook Split Design

## 🗺️ 位置与职责

本设计定义 `docs/03-operations/` 下一轮减法，重点处理：

- `docs/03-operations/monitoring.md`
- `docs/03-operations/runbook.md`

目标不是重写整个 observability model，也不是顺手重做所有 operator router，而是把：

- `monitoring.md` 压回 **operator projection / observability context page**
- `runbook.md` 保持 **canonical executable operator procedure**

`docs/03-operations/README.md` 只在 handoff 需要时做最小补充，不作为本轮主改面。

## 📁 路由表

- ops router：`../../../docs/03-operations/README.md`
- monitoring surface：`../../../docs/03-operations/monitoring.md`
- canonical runbook：`../../../docs/03-operations/runbook.md`
- governance closure：`../../../docs/03-operations/ops-governance-workflow.md`
- health verification：`../../../docs/03-operations/health-check.md`

## ✍️ 操作规范

- 本轮主改 `monitoring.md`，`runbook.md` 只做必要边界补强。
- `monitoring.md` 保留 pulse / dashboard / health / status / alerts / evidence-reading 语义，不再和 runbook 争夺 procedure ownership。
- `runbook.md` 保留 recovery / continuity / execution / acceptance procedure ownership，不回收 observability taxonomy。
- `README.md` 默认不重写；只有在 operator router wording 因本轮变化而不一致时，才做最小修正。

## 🔗 依赖关系

- 依赖 `docs/03-operations/runbook.md` 已收敛为 canonical executable path
- 依赖 `docs/03-operations/ops-governance-workflow.md` 已收敛为 governance closure page
- 依赖 `tests/unit/test_public_docs_quality.py` 中现有 monitoring projection guard
- 依赖 `docs/04-releases/_truth/continuity-observability-contract.json` 作为 continuity / observability vocabulary truth source

## 1. Problem

在 `workflow.md ↔ runbook.md` 与 `troubleshooting.md ↔ runbook.md` 已压清之后，ops docs 的下一层相邻重叠主要出现在：

1. `monitoring.md` 同时承载：
   - operator 观测入口与投影视图说明
   - 大段 metrics catalog / dashboard config / exporter reference
2. `runbook.md` 已承载：
   - canonical executable recovery steps
   - continuity chain / failure modes
   - operator acceptance 和 live CLI observability evidence

结果是：

- 读者在“先看什么观测面”与“现在开始执行恢复步骤”之间仍然没有完全清晰的边界
- `monitoring.md` 容易继续漂成 operator 主手册的旁路入口
- `monitoring.md` 还存在 navigator/schema drift：当前仍是旧 `Type: Document` 形态，且不通过 `context_compiler`

## 2. Scope assumption

用户已明确选择：

> **monitoring_runbook_first**

并进一步确认：

> `monitoring.md` 应主要是 **operator projection page**

也就是：

- 先做 `monitoring.md` ↔ `runbook.md`
- `README.md` 暂不作为主改面
- 不把本轮扩成全量 observability information architecture 重写

## 3. Approaches considered

### Approach A — monitoring owns projection; runbook owns procedure (**recommended**)

- `monitoring.md` 收敛为 operator-facing projection / observability context page
- `runbook.md` 保留 executable recovery / continuity ownership
- 修复 `monitoring.md` 的 navigator/schema drift
- deep metrics/reference 内容降级为 supporting material，而不是 operator page 的中心

**优点：**

- 与刚完成的 troubleshooting/runbook split 保持一致
- 同时解决 boundary overlap 和 `monitoring.md` 自身的 schema drift
- 让 operator path 更明确：observe -> act -> close

**缺点：**

- 需要主动收掉一部分 monitoring 页面的 reference 主体感

### Approach B — monitoring keeps hybrid role, only sharpens wording

- 保留 monitoring 的 projection + reference 双角色
- 只加强 handoff wording，并修复 schema drift

**优点：**

- 改动较小

**缺点：**

- `monitoring.md` 仍会太重
- 仍然不能很好回答“现在是在看状态，还是该开始执行 runbook？”

### Approach C — monitoring becomes a very thin operator page

- monitoring 只保留很轻的 operator routing / projection summary
- 大部分 metric/reference 内容当轮直接搬到 supporting reference/API docs

**优点：**

- boundary 最纯

**缺点：**

- 改动面明显变大
- 容易把本轮从 docs reduction 扩成大规模 content re-homing

## 4. Design decision

采用 **Approach A**。

本轮的核心不是减少页面数量，而是减少 **projection-layer / procedure-layer** 职责漂移：

- `monitoring.md` 只回答：**“现在系统看起来怎样？我该读哪个 observability surface？什么时候该切去 runbook？”**
- `runbook.md` 只回答：**“当 operator 已决定进入执行阶段，现在该执行哪些恢复/连续性步骤？”**

## 5. Target responsibility split

### 5.1 `docs/03-operations/monitoring.md`

主问题：

> 当 operator 还在观察系统状态、读取 pulse/dashboard/alerts、判断下一跳 surface 时，应该使用哪个 projection，以及如何理解这些观测结果？

保留内容：

- `bos pulse --follow`
- `bos dashboard`
- `bos health` / `bos status`
- alert context / state snapshot interpretation
- truth vs projection boundary
- 对 `runbook.md`、`ops-governance-workflow.md`、`health-check.md` 的明确 handoff

应弱化/移出：

- 让页面读起来像第二份 operator procedure 的 wording
- 与 runbook 平行的恢复/连续性 action ownership
- 大段 deep metrics / exporter / dashboard config 作为页面主重心

### 5.2 `docs/03-operations/runbook.md`

主问题：

> 当 operator 已经完成观察和判断，进入恢复/连续性动作阶段时，应该执行哪些具体步骤与验收动作？

保留内容：

- backup / restore / restart / rollout / continuity procedure
- continuity failure modes
- CLI-first observability acceptance
- governance closure handoff

应补强：

- 如有必要，在入口或 observability 边界补一句：
  - 读取状态、pulse、dashboard、alerts 先看 `monitoring.md`
  - 一旦进入恢复动作，回到 runbook

不应吸收：

- observability surface taxonomy ownership
- dashboard / metric reference catalog ownership

### 5.3 `docs/03-operations/README.md`

默认策略：

- 本轮不主改
- 只在 monitoring/runbook handoff 变化导致 operator router wording 不一致时，做最小文字桥接

## 6. Editing strategy

本轮只做四类动作：

1. **monitoring 升级为当前 navigator schema**
   - 解决旧 frontmatter / 缺 section / `context_compiler` 失败问题
2. **monitoring 收敛为 operator projection page**
   - 让页面顶部先回答 pulse / dashboard / status / alerts / evidence-routing
3. **demote deep reference bulk**
   - deep metrics / exporter / dashboard config 不再是页面中心重心
   - 本轮优先做“降级为 supporting material / linking”，而不是大规模搬迁
4. **补 focused guardrails**
   - 新增专门的 monitoring/runbook boundary test
   - 只在现有 public-docs guard 真冻结了旧行为时，做最小更新

## 7. Non-goals

- 不重写整个 observability reference system
- 不重写 `docs/03-operations/README.md`
- 不顺手做广泛 API / reference docs 迁移
- 不借本轮改写 continuity contract truth artifacts
- 不让 `runbook.md` 回收 monitoring taxonomy

## 8. Success criteria

本轮完成后，读者应能快速回答：

1. 我现在是在 **watch / interpret / choose next surface**，还是已经进入 **execute / recover / validate continuity**？
2. 如果还在看状态，为什么应该留在 `monitoring.md`
3. 如果已经要开始执行恢复动作，为什么应该直接跳到 `runbook.md`
4. 如果需要 closure / evidence filing，为什么应该跳到 `ops-governance-workflow.md`

同时应满足：

- `monitoring.md` 通过 navigator validation，并读起来像 operator projection page
- `runbook.md` 继续保持 canonical operator procedure 身份
- `README.md` 保持稳定，除非真的需要极小 router wording touch

## 9. Validation

应新增 focused guard：

- `tests/unit/test_operations_monitoring_runbook_boundaries.py`

建议守卫职责：

1. monitoring 必须保留 projection / observability / truth-vs-projection 语义
2. monitoring 不再保留 canonical procedure ownership
3. runbook 必须继续保留 executable procedure ownership，并在需要时指向 monitoring 作为 observability context

应复用的现有守卫：

- `tests/unit/test_public_docs_quality.py`
- `context_compiler --validate` for touched docs
- `tests/unit/test_docs_role_entry_routing.py`（仅当 README 发生变动）

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-27-operations-monitoring-runbook-split-design.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/monitoring.md
python3 -m pytest tests/unit/test_public_docs_quality.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- spec：`docs/superpowers/specs/2026-05-27-operations-monitoring-runbook-split-design.md`
- operator router：`docs/03-operations/README.md`
- monitoring surface：`docs/03-operations/monitoring.md`
- procedure surface：`docs/03-operations/runbook.md`
- closure surface：`docs/03-operations/ops-governance-workflow.md`

## 🔄 如何更新本文件

- 若 scope assumption 改变，先更新本 spec 再继续写 implementation plan。
- 若后续发现 deep metrics/reference 内容必须大规模迁移，拆成后续独立 wave，而不是在本轮扩大 scope。
- 修改后运行 `context_compiler --validate`，确认 spec 结构与 sections 完整。
