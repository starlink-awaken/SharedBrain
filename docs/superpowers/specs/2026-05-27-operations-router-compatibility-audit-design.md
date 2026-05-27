---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-27
Updated: '2026-05-27'
Layer: L2
Domain: product-strategy
Summary: Design for cleaning up the canonical operations router and compatibility index so they reflect the stabilized operator surface model.
---

# SharedBrain Operations Router and Compatibility Audit Design

## 🗺️ 位置与职责

本设计定义 `docs/03-operations/README.md` 与 `docs/40-operations/` 周边入口的下一轮小型清理，重点处理：

- `docs/03-operations/README.md`
- `docs/40-operations/README.md`

目标不是再重写 `monitoring.md`、`troubleshooting.md`、`runbook.md` 或 `ops-governance-workflow.md`，而是让 canonical router 与 compatibility index 跟上已经稳定下来的四表面 operator 模型。

## 📁 路由表

- canonical operator router：`../../../docs/03-operations/README.md`
- compatibility index：`../../../docs/40-operations/README.md`
- canonical observe surface：`../../../docs/03-operations/monitoring.md`
- canonical diagnose surface：`../../../docs/03-operations/troubleshooting.md`
- canonical execute surface：`../../../docs/03-operations/runbook.md`
- canonical close surface：`../../../docs/03-operations/ops-governance-workflow.md`

## ✍️ 操作规范

- 本轮主改 router/index 页面，不重开相邻 canonical 内容页的大波次重写。
- `docs/03-operations/README.md` 保持 canonical router 身份，只做 wording / route-table / quick-entry 清理。
- `docs/40-operations/README.md` 保持 compatibility-only index 身份；如果 schema 漂移，顺手升级到当前 navigator 结构。
- `docs/40-operations/` 下的兼容 leaf redirect 文件默认不动，除非出现明显 wording mismatch 且能用极小改动修正。

## 🔗 依赖关系

- 依赖 `docs/03-operations/monitoring.md`、`troubleshooting.md`、`runbook.md`、`ops-governance-workflow.md` 已经完成相邻边界减法
- 依赖 `tests/unit/test_public_docs_quality.py`
- 依赖 `tests/unit/test_docs_role_entry_routing.py`

## 1. Problem

在 `monitoring.md`、`troubleshooting.md`、`runbook.md`、`ops-governance-workflow.md` 的角色已逐步压清之后，顶层入口仍留有两个小残留：

1. `docs/03-operations/README.md` 中还有一些旧措辞，例如：
   - “监控看板 / 监控配置”
   - “日常运维操作”
   - role entry 和 quick-entry wording 还不完全体现 observe / diagnose / execute / close 的四表面模型
2. `docs/40-operations/README.md` 仍是旧 `Type: Document` compatibility index 形态
   - 它还没有升级到当前 navigator schema
   - 它需要更明确地表现为 compatibility-only，而不是旧 active homepage 的残影

结果是：

- canonical router 与 compatibility index 还没有完全跟上已经稳定的 operator journey
- 新入口与旧入口之间仍可能让读者感到“好像有两套入口语义”

## 2. Scope assumption

用户已明确选择：

> **readme_plus_compat_bundle**

并进一步选择：

> **Approach A — Router wording cleanup + compatibility schema normalization**

也就是：

- 做 `docs/03-operations/README.md` + `docs/40-operations/README.md`
- 不做 full compatibility packet sweep
- compatibility leaf redirect 文件只在出现明显 mismatch 时做极小修正

## 3. Approaches considered

### Approach A — router cleanup + compatibility schema normalization (**recommended**)

- `docs/03-operations/README.md` 保持 canonical router，只清理仍残留旧 operator story 的 wording
- `docs/40-operations/README.md` 升级到当前 schema，并强化 compatibility-only 语义
- `docs/40-operations/` 叶子兼容页尽量不动

**优点：**

- 改动最小且足以清理剩余入口漂移
- 不重新打开已稳定的 canonical 内容页
- 风险低，适合作为这一支 docs reduction 的收口波次

**缺点：**

- 不是全 compatibility packet 的彻底整治

### Approach B — full compatibility packet cleanup

- 在 A 基础上，再 sweep `docs/40-operations/` 下多个兼容 leaf
- 统一 wording / schema / redirect narrative

**优点：**

- 更彻底

**缺点：**

- 波次更大
- 更容易扩 scope 到不必要的兼容资产整理

### Approach C — canonical-first cleanup only

- 只动 `docs/03-operations/README.md`
- `docs/40-operations/` 以后再说

**优点：**

- 最快

**缺点：**

- 旧入口层会继续落后于 canonical router

## 4. Design decision

采用 **Approach A**。

本轮的核心不是再做一轮内容边界减法，而是让入口层和兼容层与已经完成的边界减法保持一致：

- `docs/03-operations/README.md` 回答：**“作为 operator，我现在该从哪一个 canonical surface 进入？”**
- `docs/40-operations/README.md` 回答：**“如果我通过旧 public path 进来，canonical surface 现在在哪里？”**

## 5. Target responsibility split

### 5.1 `docs/03-operations/README.md`

主问题：

> 作为 operator / SRE，面对 observe、diagnose、execute、close 四种意图时，应该从哪个 canonical page 进入？

应保留：

- top-level router
- quick operator paths
- route table / role entry
- 对 canonical surfaces 的简洁区分

应弱化/修正：

- 会模糊四表面边界的旧措辞
- 让 `monitoring.md` 看起来只是“监控配置页”的 wording
- 让 `runbook.md` 看起来包办一切的 wording

### 5.2 `docs/40-operations/README.md`

主问题：

> 如果读者通过旧 `docs/40-operations/` 入口进入，当前 canonical 入口在哪里？

应保留：

- compatibility index
- canonical entrypoint links
- “prefer `docs/03-operations/` tree” 语义

应补强：

- 当前 navigator schema/frontmatter/required sections
- 更清晰的 compatibility-only positioning

不应吸收：

- 新的 operator model 详细解释
- active operations homepage 的职责

### 5.3 compatibility leaf files

默认策略：

- 不主改
- 仅当 README/index 清理后发现 wording 与 canonical router 明显冲突时，做最小补丁

## 6. Editing strategy

本轮只做三类动作：

1. **canonical router wording cleanup**
   - 让 `docs/03-operations/README.md` 的 quick-entry / role-entry / route-table 与四表面模型一致
2. **compatibility index schema normalization**
   - 把 `docs/40-operations/README.md` 升级到当前 navigator 结构
   - 强化 compatibility-only 定位
3. **focused guardrails**
   - 新增专门的 router/compatibility boundary test
   - 继续复用 public docs 与 role-entry routing guards

## 7. Non-goals

- 不重写 `monitoring.md`
- 不重写 `troubleshooting.md`
- 不重写 `runbook.md`
- 不重写 `ops-governance-workflow.md`
- 不做 full `docs/40-operations/` compatibility packet sweep
- 不处理与本次 operator router 无关的 public docs

## 8. Success criteria

本轮完成后，读者应能快速回答：

1. 从 canonical router 进入时，observe / diagnose / execute / close 各自去哪一页？
2. 从 old public path 进入时，当前 canonical 入口在哪里？
3. compatibility layer 是否只是 redirect/index，而不是第二套 active router？

同时应满足：

- `docs/03-operations/README.md` 读起来像清晰的 canonical router
- `docs/40-operations/README.md` 读起来像 compatibility-only index
- compatibility leaf files 继续保持 thin redirect 语义，除非极小修正确有必要

## 9. Validation

应新增 focused guard：

- `tests/unit/test_operations_router_compatibility_boundaries.py`

建议守卫职责：

1. canonical `docs/03-operations/README.md` 必须呈现 observe / diagnose / execute / close 四表面模型
2. `docs/40-operations/README.md` 必须是 compatibility-only index，并指向 canonical `docs/03-operations/` 入口
3. compatibility layer 不应再表现成 competing operations homepage

应复用的现有守卫：

- `tests/unit/test_public_docs_quality.py`
- `tests/unit/test_docs_role_entry_routing.py`
- `context_compiler --validate` for touched docs

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-27-operations-router-compatibility-audit-design.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/README.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/40-operations/README.md
python3 -m pytest tests/unit/test_public_docs_quality.py tests/unit/test_docs_role_entry_routing.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- spec：`docs/superpowers/specs/2026-05-27-operations-router-compatibility-audit-design.md`
- canonical router：`docs/03-operations/README.md`
- compatibility index：`docs/40-operations/README.md`
- compatibility leaf examples：`docs/40-operations/46-runbook.md`、`docs/40-operations/47-ops-governance-workflow.md`、`docs/40-operations/60-troubleshooting-guide.md`

## 🔄 如何更新本文件

- 若 scope 从 README+compat bundle 扩大为 full compatibility sweep，先更新本 spec 再继续。
- 若 implementation 中发现 leaf redirects 存在系统性 wording mismatch，再拆成后续独立 wave，而不是自动扩大本轮。
- 修改后运行 `context_compiler --validate`，确认 spec 结构与 sections 完整。
