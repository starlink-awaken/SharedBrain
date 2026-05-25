---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-17'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/specs
Summary: Design draft for turning the ecosystem surface manifest into an executable CLI onboarding experience.
Tags:
  - ecosystem
  - onboarding
  - cli
  - manifest
  - design
---

# Ecosystem Executable Onboarding Design

## 🗺️ 位置与职责

本文件位于 `docs/superpowers/specs/`，用于冻结“把 ecosystem surface manifest 变成可执行 CLI onboarding 入口”的设计边界。  
它不是实现文件；它的职责是明确下一轮产品功能迭代应该新增什么 CLI 体验、复用哪些 truth artifacts、以及如何验证体验没有再次漂回“只有文档、没有入口”的状态。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/90-internal/archive/superpowers/specs/2026-05-17-ecosystem-executable-onboarding-design.md` | 本设计草案 | 需要确认 executable onboarding 范围时 |
| `docs/04-releases/_truth/ecosystem-surface-manifest.json` | canonical per-surface source-map | 需要读取 starter / smoke / rollback / proof 路由时 |
| `docs/04-releases/_truth/ecosystem-operator-readiness.json` | per-surface readiness records | 需要展示 readiness / fail-close posture 时 |
| `docs/04-releases/_truth/ecosystem-adoption-gate.json` | rollout class / promotion criteria | 需要展示 adoption posture 时 |
| `docs/04-releases/_truth/ecosystem-supported-journeys.json` | compatibility journey source-map | 需要对齐 surface 与 journey 映射时 |
| `bin/bos_cli/command_registry.py` | CLI command registration | 需要新增用户入口命令时 |
| `bin/bos_cli/help_cmd.py` | grouped help / quick-start | 需要暴露新入口时 |
| `bin/bos_cli/init_cmd.py` | guided first-run onboarding | 需要决定是否复用 init/wizard 入口时 |

## Problem

上一轮已经把 ecosystem 的 per-surface truth 收口到了 `ecosystem-surface-manifest.json`。  
这解决了 machine-readable source-map 分散、重复、易漂移的问题，但对真实用户来说，入口依旧偏“先看文档，再自己拼路径和命令”：

1. `role-ecosystem-packaging.md` 已经能解释三条 surface，但它仍然是 narrative guide。
2. `demos/examples/ecosystem/README.md` 已经是人类 landing，但它仍然不是 CLI 入口。
3. manifest 已经能表达 starter / smoke / rollback / readiness / proof，但 CLI 还没有消费它。

结果是：**机器知道去哪，用户也能看懂，但 CLI 还不能直接把这份 source-map 变成一次明确的 onboarding 动作。**

## Assumption

本设计基于一个明确假设：  
**在用户离线时，下一轮优先级默认选择 “Executable onboarding” 而不是继续扩大 docs narrative 或单纯治理细化。**

如果用户回来后改选别的方向，这份 spec 可以废弃；它不要求当前立即进入实现。

## Design goals

1. 给 ecosystem surfaces 一个 **可发现、可执行、CLI-first** 的统一入口。
2. 复用已经建立好的 manifest / readiness / adoption truths，而不是再造一套新配置。
3. 缩短“我该从哪条 surface 开始”的决策路径。
4. 保持离线优先：默认不依赖 daemon，不自动跑高风险 smoke 命令。
5. 让体验是产品入口，而不是又一层文档包装。

## Non-goals

本轮设计 **不** 包含：

1. 自动执行 plugin / MCP / federation 的 smoke commands
2. 新增 daemon API、BOS-URI runtime surface 或治理模型
3. 改写现有 manifest contract
4. 把 ecosystem surfaces 提升为 runtime core default path
5. 替换 `bos init --wizard`、`bos help`、`bos doctor` 的已有职责

## Approaches considered

### Option A — 新增 `bos ecosystem` 命令族（**Recommended**）

新增专用 CLI 入口，直接从 `ecosystem-surface-manifest.json` 读取 surface packet，并结合 readiness / adoption truths 展示可执行 onboarding 信息。

候选子命令：

1. `bos ecosystem list`
2. `bos ecosystem show <surface>`
3. `bos ecosystem doctor [--surface <surface>]`

**Pros**

- 用户心智清晰：ecosystem 问题有独立入口
- manifest 有了真正的 runtime consumer
- 后续可以继续扩展 JSON 输出、TUI、wizard，而不污染 `help` / `doctor`

**Cons**

- 引入新的顶层命令面，需要在帮助系统里重新教育用户
- 需要维护 CLI 输出契约和单测

### Option B — 只增强 `bos help` / `bos init --wizard`

不新增命令，而是在帮助和初始化流程中插入 ecosystem starter packet。

**Pros**

- 新命令最少
- 复用已有 onboarding entrypoints

**Cons**

- `help` 仍然偏目录型，不适合作为长期 product surface
- `init` 面向 first-run system bootstrap，不适合作为 ecosystem 日常入口
- manifest 仍没有一个稳定的直接 consumer

### Option C — 扩展 `bos doctor`，把 ecosystem onboarding 当成诊断结果

在 `bos doctor` 中新增 ecosystem section，既做 contract check，也附带 next-step guidance。

**Pros**

- 复用已有“给建议 + 输出状态”模式
- 对 operator 熟悉

**Cons**

- doctor 的主职责是诊断，不是 onboarding
- 会把“我要开始用哪个 surface”与“系统是否健康”混在一起
- 不适合作为 list/show 风格的 discovery surface

## Selected design

选择 **Option A**：新增 `bos ecosystem` 命令族，并保持第一轮范围尽量小。

第一轮只做 **read-only / guidance-first** CLI：

1. `bos ecosystem list`
   - 列出 `plugin` / `mcp` / `federation`
   - 展示 primary actor、starter type、adoption class、readiness level
2. `bos ecosystem show <surface>`
   - 展示单 surface 的 onboarding packet：
     - choose-when
     - entrypoint
     - starter asset
     - smoke commands
     - rollback path
     - readiness / proof refs
3. `bos ecosystem doctor [--surface <surface>]`
   - 离线检查 truth refs / starter paths / proof refs / docs refs 是否存在
   - 输出 actionable next steps
   - **不执行** smoke commands，只展示和验证引用存在性

## Why this is the right slice now

manifest consolidation 刚完成，最需要的是一个“把 source-map 变成产品入口”的 consumer。  
如果现在继续只补 docs narrative，用户仍然要自己在 guide / README / truth files 之间跳转。  
`bos ecosystem` 让 SharedBrain 第一次拥有一个明确的 ecosystem discovery surface，同时不触碰 runtime core、不引入网络依赖，也不把体验塞进错误的命令语义里。

## User-facing experience

### `bos ecosystem list`

目标：回答 “我有哪些 surface 可选，我应该先看哪个？”

建议输出字段：

1. `surface`
2. `primary_actor`
3. `starter_mode`
4. `adoption_class`
5. `readiness_level`
6. `starter_sample_ref`

文本模式偏表格；`--json` 返回 machine-readable packet，供未来 UI / docs / automation 复用。

### `bos ecosystem show <surface>`

目标：回答 “如果我选了这条 surface，下一步具体做什么？”

建议展示顺序：

1. One-line choose-when summary
2. Canonical entrypoint
3. Starter path
4. Ordered starter steps
5. Smoke commands
6. Rollback path
7. Readiness + proof references
8. Boundary note

### `bos ecosystem doctor`

目标：回答 “这条 onboarding packet 现在是不是完整可信的？”

检查范围：

1. manifest 文件可加载且结构合法
2. referenced starter path / entrypoint / rollback doc / readiness doc / proof refs 存在
3. adoption gate / operator readiness / supported journeys 与 manifest 的 surface/journey 仍一致
4. 若发现缺项，输出明确缺失项与修复建议

## Component design

### 1. CLI command module

新增建议文件：`bin/bos_cli/ecosystem_cmd.py`

职责：

- 注册 `ecosystem` 顶层命令
- 处理 `list` / `show` / `doctor`
- 支持文本输出与 `--json`

### 2. Manifest loading layer

建议在同文件内先保持轻量实现，使用 typed helpers / dataclasses 封装：

1. load manifest
2. load adoption gate
3. load operator readiness
4. load supported journeys

如果文件开始膨胀，再拆到 `bin/bos_cli/ecosystem_contracts.py`。

### 3. Presentation layer

文本输出遵循现有 CLI 风格：

- `list`：紧凑表格
- `show`：按 section 输出
- `doctor`：PASS / WARN / FAIL + next-step hints

JSON 输出保持结构稳定，供未来 dashboard / docs tooling / tests 直接消费。

## Data flow

### `bos ecosystem list`

1. 读取 `ecosystem-surface-manifest.json`
2. 读取 `ecosystem-adoption-gate.json`
3. 读取 `ecosystem-operator-readiness.json`
4. 合并每个 surface 的摘要字段
5. 输出 table / JSON

### `bos ecosystem show <surface>`

1. 校验 surface 是否为 `plugin|mcp|federation`
2. 从 manifest 取 canonical packet
3. 从 adoption gate / operator readiness enrich 当前 rollout/readiness posture
4. 输出 single-surface onboarding guide

### `bos ecosystem doctor`

1. 加载 4 个 truth artifacts
2. 验证 surface consistency
3. 验证路径存在
4. 构造离线诊断结果
5. 输出 summary 与 actionable fixes

## Error handling

1. **Unknown surface**
   - CLI 直接报错并列出允许值：`plugin`, `mcp`, `federation`
2. **Missing truth artifact**
   - `doctor` 返回 FAIL
   - `list/show` 返回明确错误，而不是 silent fallback
3. **Invalid JSON / contract drift**
   - 输出 manifest/adoption/readiness/journey 哪一份失败
4. **Missing referenced path**
   - 输出缺失 ref 与 owning surface
5. **Partial enrich failure**
   - 不伪装成功；显式说明是 manifest 基础数据可读，但 enrich truth 缺失

## Testing strategy

最小测试集建议：

1. `tests/unit/bin/test_ecosystem_cmd.py`
   - parser registration
   - `list/show/doctor` 文本与 JSON 输出
   - unknown surface / missing truth / drift cases
2. 扩展现有 ecosystem truth tests
   - manifest remains CLI-consumable
   - `list/show` 所需字段不可缺失
3. 帮助系统回归
   - `help_cmd.py` / grouped help 暴露 `ecosystem`
4. public docs / release docs routing
   - narrative docs 指向新的 CLI 入口

## File-level scope

预期第一轮实现会触碰：

1. `bin/bos_cli/ecosystem_cmd.py`（新增）
2. `bin/bos_cli/command_registry.py`
3. `bin/bos_cli/help_cmd.py`
4. `tests/unit/bin/test_ecosystem_cmd.py`（新增）
5. 可能的 docs routing：
   - `docs/01-users/03-guides/role-ecosystem-packaging.md`
   - `demos/examples/ecosystem/README.md`
   - `docs/04-releases/README.md`

## Validation commands

```bash
python3 -m pytest \
  tests/unit/bin/test_ecosystem_cmd.py \
  tests/unit/test_ecosystem_starter_kit_baseline.py \
  tests/unit/test_ecosystem_adoption_gate.py \
  tests/unit/test_public_docs_quality.py \
  tests/unit/scripts/test_governance_gate_scripts.py \
  -q --override-ini="addopts=" --tb=no

ruff check bin/bos_cli/ecosystem_cmd.py tests/unit/bin/test_ecosystem_cmd.py
```

## Scope check

这是一个单波次可落地的产品化切片：

- 它把新 manifest 变成直接用户价值；
- 它不要求 runtime 变化；
- 它保留后续扩展空间（真正执行 smoke、wizard 化、TUI 化、dashboard 集成）。

因此它适合作为 manifest wave 之后的下一轮产品功能迭代。

## ✍️ 操作规范

- 第一轮只做 read-only onboarding，不做自动执行。
- CLI 文案必须明确 ecosystem surfaces 不是 runtime core default path。
- 所有 summary 字段优先读取 manifest，其他 truth 只做 enrich 或 consistency check。

## 🔗 依赖关系

- 依赖于：`ecosystem-surface-manifest.json`、`ecosystem-adoption-gate.json`、`ecosystem-operator-readiness.json`、`ecosystem-supported-journeys.json`
- 被依赖于：后续 executable onboarding 实现、help routing、ecosystem UX docs

## ✅ 验证与测试

- 设计阶段：人工 review 本 spec 的 scope / semantics / command naming
- 实现阶段：新增 `test_ecosystem_cmd.py` + 现有 ecosystem governance / docs tests

## 📚 文档位置

- 用户 guide：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- starter landing：`demos/examples/ecosystem/README.md`
- release truth：`docs/04-releases/_truth/`

## 🔄 如何更新本文件

- 若用户改选 `guided_starter_ux` 或 `governance_release_ux`，直接废弃本草案并新写对应 spec
- 若继续采用本方向，后续只允许收紧 scope，不要顺手把 smoke execution / daemon integration 一并塞进第一轮
