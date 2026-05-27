---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-27
Updated: '2026-05-27'
Layer: L2
Domain: product-strategy
Summary: Design for a narrow cleanup of adjacent operations docs wording so nearby guides no longer present docs/40-operations as an active operator entrypoint.
---

# SharedBrain Operations Adjacent Routing Cleanup Design

## 🗺️ 位置与职责

本设计定义一轮**轻量收尾**：在 `docs/03-operations/README.md` 与 `docs/40-operations/README.md` 的边界已经稳定后，只清理周边少量文档中仍把 `docs/40-operations/` 描述为当前运维/部署入口的残留表述。

目标不是重开新的 operations reduction 波次，而是让相邻入口、目录说明和 routing table 与当前 canonical-vs-compatibility 事实保持一致。

## 📁 路由表

- canonical operations router：`../../../docs/03-operations/README.md`
- compatibility operations index：`../../../docs/40-operations/README.md`
- onboarding guide candidate：`../../../docs/01-users/01-getting-started/detailed-start.md`
- directory reference candidate：`../../../docs/BOS_URI_REFERENCE.md`
- adjacent routing table candidate：`../../../docs/01-users/03-guides/canonical-routing-table.md`

## ✍️ 操作规范

- 本轮只处理**明显 stale wording** 与 **1 个相邻 routing table 条目**。
- 不改 `docs/03-operations/README.md` / `docs/40-operations/README.md` 主体结构。
- 不做 full compatibility sweep，不扩到 `docs/40-operations/` leaf redirect packet。
- 只有在表述会误导读者把 `docs/40-operations/` 当成 active operator homepage 时才纳入修改。

## 🔗 依赖关系

- 依赖 `docs/03-operations/README.md` 已稳定为 canonical operator router
- 依赖 `docs/40-operations/README.md` 已稳定为 compatibility-only index
- 依赖 `docs/40-operations/46-runbook.md` 作为更精确的 runbook compatibility leaf
- 依赖现有 docs boundary / public docs tests 继续约束 canonical-vs-compatibility 语义

## 1. Problem

虽然 operations packet 的主入口边界已经收紧，但周边仍有少量文档保留旧叙述：

1. `docs/01-users/01-getting-started/detailed-start.md`
   - 仍写着“部署请转到 `docs/40-operations/`”
   - 这会把兼容目录重新呈现成当前部署入口
2. `docs/BOS_URI_REFERENCE.md`
   - 目录职责表仍把 `40-operations/` 描述成“运维、部署、故障排查 | 生产运维”
   - 这与当前 `03-operations/` canonical / `40-operations/` compatibility 的边界冲突
3. `docs/01-users/03-guides/canonical-routing-table.md`
   - `Operations runbook` 一行的 compatibility path 仍写成 `docs/40-operations/README.md`
   - 这比 `docs/40-operations/46-runbook.md` 更弱、更像回到 index 而不是对应 leaf

这些残留不会破坏主结构，但会继续让新读者或维护者误以为 `docs/40-operations/` 仍是 active router。

## 2. Scope assumption

用户已明确选择：

> **B — 在最小范围上，再顺手修 1-2 个相邻 routing table 条目**

因此本轮范围固定为：

- 必修明显 stale wording
- 顺手修正最直接的相邻 routing table drift
- 不扩成新一轮 docs packet cleanup

## 3. Approaches considered

### Approach A — stale wording only

- 只改 `detailed-start.md` 与 `BOS_URI_REFERENCE.md`

**优点：**

- 改动最小
- 风险最低

**缺点：**

- 相邻 routing table 仍会保留一个不够精确的 compatibility path

### Approach B — stale wording + one adjacent routing-table correction (**recommended**)

- 改 `detailed-start.md`
- 改 `BOS_URI_REFERENCE.md`
- 再修 `canonical-routing-table.md` 里 `Operations runbook` 的 compatibility path

**优点：**

- 仍然很小，但把最直观的周边漂移一次收掉
- 不需要再开大波次

**缺点：**

- 比纯 wording cleanup 多一个触点

### Approach C — broader adjacent sweep

- 把 `docs/01-users/README.md`、`docs/02-developers/README.md`、`docs/04-releases/README.md` 等都一起改

**优点：**

- 看起来更“彻底”

**缺点：**

- 容易把仍然正确的 historical/process route 表述也卷进来
- 会从收尾变成新的 docs sweep

## 4. Design decision

采用 **Approach B**。

理由是：`detailed-start.md` 与 `BOS_URI_REFERENCE.md` 都属于明显过期表述，必须处理；而 `canonical-routing-table.md` 的 `Operations runbook` compatibility path 也属于同一类邻接漂移，用一次小修把它对齐到 `46-runbook.md`，能避免继续把 compatibility index 误当作 runbook 对应入口。

## 5. File-by-file design

### 5.1 `docs/01-users/01-getting-started/detailed-start.md`

把：

- “部署请转到 `docs/40-operations/`”

改成更精确的 canonical 表述，例如：

- 部署请转到 `docs/03-operations/README.md` 或其 canonical deployment surface

目标是让 onboarding guide 不再把兼容目录说成现行部署手册入口。

### 5.2 `docs/BOS_URI_REFERENCE.md`

收紧目录职责表：

- `03-operations/` 应明确为当前 operations / operator routing surface
- `40-operations/` 应明确为 legacy compatibility / historical operations paths

目标是让目录导航的说法与当前 docs packet 边界一致，而不是继续保留迁移前的口径。

### 5.3 `docs/01-users/03-guides/canonical-routing-table.md`

仅修改 `Operations runbook` 一行：

- canonical path 保持 `docs/03-operations/runbook.md`
- compatibility path 改为 `docs/40-operations/46-runbook.md`

不修改其他行，因为当前没有看到同级别 drift。

## 6. Non-goals

- 不重写 `docs/03-operations/README.md`
- 不重写 `docs/40-operations/README.md`
- 不改 `docs/01-users/README.md` / `docs/02-developers/README.md` / `docs/04-releases/README.md` 中仍然正确的 historical/process route 说明
- 不 sweep `docs/40-operations/` leaf files
- 不做新的 operator journey / router redesign

## 7. Success criteria

本轮完成后应满足：

1. 周边文档不再把 `docs/40-operations/` 描述成当前部署或运维入口
2. `BOS_URI_REFERENCE.md` 中 `03-operations/` 与 `40-operations/` 的职责边界与现状一致
3. `canonical-routing-table.md` 中 `Operations runbook` 的 compatibility path 指向最贴近的 compatibility leaf
4. 修改量保持在轻量收尾级别，不引出新的 packet-scale 清理

## 8. Validation

- 运行与 docs routing / boundary 直接相关的现有测试
- 运行必要的文档结构校验（若目标文件需要）
- 确认没有新的文档把 `docs/40-operations/` 重新呈现为 active operator homepage

## ✅ 验证与测试

```bash
.venv/bin/python -m pytest tests/unit/test_public_docs_quality.py tests/unit/test_docs_truth_boundaries.py tests/unit/test_docs_role_entry_routing.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- canonical ops router：`docs/03-operations/README.md`
- compatibility ops index：`docs/40-operations/README.md`
- onboarding guide：`docs/01-users/01-getting-started/detailed-start.md`
- routing reference：`docs/01-users/03-guides/canonical-routing-table.md`
- directory reference：`docs/BOS_URI_REFERENCE.md`

## 🔄 如何更新本文件

- 只有在新的相邻文档再次把 `docs/40-operations/` 说成 active operator entrypoint 时，才扩写本设计。
- 如果收尾范围扩大到多个 packet 或多张 routing table，应拆成新的 spec，而不是继续膨胀本文件。
