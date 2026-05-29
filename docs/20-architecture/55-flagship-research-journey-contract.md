---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-29'
Authority: docs/99-internal/05-wip/active/20260529-flagship-research-journey.yaml
Layer: L3
Domain: docs
Summary: Architecture companion for the machine-readable flagship research journey contract.
Tags:
- architecture
- flagship-journey
- contract
- result-home
---

# SharedBrain Flagship Research Journey Contract

## 🗺️ 位置与职责

本文件解释 `docs/99-internal/05-wip/active/20260529-flagship-research-journey.yaml` 这份 machine-readable flagship journey contract。它把批准过的旗舰旅程收束成一个可验证对象，而不是只停留在 narrative truth。

## 📁 路由表

- flagship journey blueprint：`52-flagship-research-result-home-journey.md`
- workspace portfolio registry companion：`53-workspace-portfolio-registry.md`
- active contract SSOT：`../99-internal/05-wip/active/20260529-flagship-research-journey.yaml`
- implementation spec：`../superpowers/specs/2026-05-24-flagship-research-journey-design.md`

## ✍️ 操作规范

- `activation_anchor` 固定 runtime-home activation chain，不得漂移成 subsystem first hop。
- `primary_backplanes` 只记录当前批准的主链：`minerva + sophia + kronos + SSOT`。
- `supporting_projects` 和 `supporting_growth_surfaces` 只能表达 supporting surfaces，不能重新定义 primary chain。
- `result_home_fields` 必须覆盖旗舰旅程的最小 durable object contract。

## 🔗 依赖关系

- 依赖 `52-flagship-research-result-home-journey.md` 提供 narrative / architecture truth
- 依赖 `53-workspace-portfolio-registry.md` 与 `workspace_portfolio_registry.py` 提供 project-card truth
- 被 `flagship_research_journey.py` 与 focused contract tests 使用

## 1. Contract sections

- `activation_anchor`：运行时激活链
- `primary_backplanes`：当前主旗舰链
- `supporting_projects`：非主链但需要明确接入的项目
- `supporting_growth_surfaces`：MCP / plugin / federation 等 opt-in growth surfaces
- `result_home_fields`：result-home object 最小字段集
- `failure_modes`：禁止静默失败的显式降级面
- `out_of_scope_projects`：当前故意不纳入 primary chain 的项目

## 2. Validation boundary

`flagship_research_journey.py` 必须通过 `WorkspacePortfolioRegistry` 校验：

1. `primary_backplanes.project_id` 必须存在于 workspace portfolio registry
2. `primary_backplanes.capability_ref` 必须属于对应 project card
3. `supporting_projects` 也必须遵守同样的 project/capability 对应关系

这让旗舰旅程 contract 和 project-card truth 保持单一来源，而不是出现第二套 project/capability registry。

## 3. Why this contract exists

它让 SharedBrain 的 flagship research journey 同时具备三层真相：

1. narrative truth：`README.md` / `PRODUCT_ARCHITECTURE.md`
2. architecture truth：`52-flagship-research-result-home-journey.md`
3. machine-readable truth：`20260529-flagship-research-journey.yaml`

没有这层 contract，approved journey 仍然只是文案，不是可加载、可测试、可验证的对象。

## ✅ 验证与测试

```bash
python3 organs/D_Logos/organs/context_compiler.py --validate docs/20-architecture/55-flagship-research-journey-contract.md
/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python -m pytest tests/unit/test_flagship_research_journey_contract.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- journey blueprint：`docs/20-architecture/52-flagship-research-result-home-journey.md`
- portfolio registry：`docs/20-architecture/53-workspace-portfolio-registry.md`
- machine-readable contract：`docs/99-internal/05-wip/active/20260529-flagship-research-journey.yaml`
- typed loader：`nucleus/Z-Microkernel/organs/flagship_research_journey.py`

## 🔄 如何更新本文件

- 当 primary_backplanes、supporting surfaces 或 result-home fields 变化时更新
- 当 loader validation boundary 变化时同步更新
- 修改后运行 `context_compiler --validate` 与 focused contract tests
