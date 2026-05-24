---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md
Layer: L3
Domain: docs
Summary: Product-facing ecosystem control plane companion that maps SharedBrain to sibling projects without changing runtime dependency law.
Tags:
- architecture
- product
- ecosystem
- control-plane
- runtime-console
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainEcosystemControlPlaneModelV1) :
    Define(Goal)  : 给出 SharedBrain 作为 Workspace ecosystem control plane 的产品层架构表达
    Define(Scope) : sibling project role map, runtime kernel boundary, operator control plane, product surfaces
□ (Model_Useful ↔ reviewers_can_explain_what_SharedBrain_owns_vs_integrates_without_everything_app_drift)
Constraint: "[!!] Preserve the runtime dependency law and prefer integration-first over merger-first"
```

## 🗺️ 位置与职责

本文件是 SharedBrain 的产品层 companion 文档：它不重写 `40/41/42` 的 runtime truth，而是在其之上说明 SharedBrain 在 `~/Workspace` 项目族中的产品角色、外部能力系统边界，以及为什么当前阶段只收敛到一个主旗舰 surface。

## 📁 路由表

- runtime layer model：`40-vnext-layer-model.md`
- runtime contract map：`41-hive-continuum-contract-map.md`
- semantic mapping registry：`42-semantic-physical-mapping-matrix.md`
- product baseline：`../../PRODUCT_ARCHITECTURE.md`
- approved design spec：`../superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md`

## ✍️ 操作规范

- 先定义 SharedBrain 拥有什么，再定义它集成什么。
- sibling projects 默认按 substrate / service / registry / method engine / operator tool 分类，不默认合并到本仓库。
- Product surfaces 必须服从 runtime truth，不能绕开 execution / governance / approval / observability 实际契约。
- 本文件用于收敛产品词汇，不用于引入新的 root runtime layer。

## 🔗 依赖关系

- 依赖 `docs/20-architecture/40-vnext-layer-model.md`
- 依赖 `docs/20-architecture/41-hive-continuum-contract-map.md`
- 依赖 `PRODUCT_ARCHITECTURE.md`
- 依赖 `docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/43-ecosystem-control-plane-model.md
python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="
```

## 📚 文档位置

- runtime packet：`40-vnext-layer-model.md`
- contract packet：`41-hive-continuum-contract-map.md`
- mapping registry：`42-semantic-physical-mapping-matrix.md`
- product baseline：`../../PRODUCT_ARCHITECTURE.md`

## 🔄 如何更新本文件

- 当 SharedBrain 的主定位、主旗舰 surface、或 sibling-project role map 变化时更新。
- 当 control-plane verbs 或 integration model 有新的 SSOT 时补充相应链接。
- 修改后运行 `context_compiler --validate`。

# SharedBrain Ecosystem Control Plane Model

## 1. Layered product model

### L0 — External capability substrates

SharedBrain 外围的能力系统继续独立演进，但必须能被 SharedBrain 解释和接入：

- `KOS` — knowledge substrate
- `Agora` / `gateway` — service convergence and ingress
- `agentmesh` — scheduling substrate
- `MetaOS` / `eCOS` — method engines
- `Forge` / `bos-skill-cli` — tool and skill asset systems

这些系统不是噪音，而是 **external capability substrates**。

### L1 — SharedBrain runtime kernel

SharedBrain 的 `nucleus/` + `organs/` 仍然是 **SharedBrain runtime kernel**，负责：

- execution
- routing
- governance
- approvals
- observability
- runtime truth wiring

### L2 — SharedBrain control plane

在 runtime kernel 之上，SharedBrain 暴露统一的 control-plane 视角：

- capability discovery
- task submit / observe / inspect
- approval and governance flows
- topology and health views
- integration status and evidence

### L3 — Product surfaces

当前阶段只收敛一个主旗舰 surface：

1. **Agent OS Runtime Console** — primary surface
2. 其他 team / federation / research surfaces — later and secondary

## 2. Boundary rules

1. **SharedBrain organizes the ecosystem; it does not absorb it by default.**
2. **Integration-first over merger-first**：优先用 service registration、protocol adapters、BOS-URI surfaces、MCP/CLI integration。
3. **Runtime truth outranks product storytelling**：任何 operator journey 都必须可追到真实 runtime contract。
4. **One flagship surface per phase**：在 runtime console 成熟之前，不并行扩多个主入口。

## 3. Why this model matters

这个 companion 文档把 “runtime kernel + control plane + operator surface” 和 “external capability substrates” 分开表达，避免 SharedBrain 再次滑向 everything-app 叙事，同时也让未来的 capability map、control-plane verbs、integration model、operator journey 能有清晰的产品层落点。

`50-family-aware-runtime-console-blueprint.md` 会把这份 ecosystem role truth 继续推进到 journey truth：它定义 family entry 如何把工作交给 SharedBrain，SharedBrain 如何把工作交给 substrates，以及 operator journeys 如何回到 result-home and evidence loop。
