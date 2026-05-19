---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Governance Cockpit Demo Site Design

**Date:** 2026-03-26
**Status:** Proposed and approved in-session
**Scope:** Hive Sovereignty governance cockpit demo consumption surface

---

## Goal

在不引入新前端构建链、不新增第二套数据协议的前提下，把现有 `bos governance cockpit` 的 snapshot / html / bundle 能力收束成一个可复用、可分享、可被上层直接消费的 demo site 方案。

## Problem

当前治理驾驶舱已经有比较完整的控制面：

- CLI 终端视图
- `--compact` / `--card`
- `--json --compact`
- `--snapshot`
- `--snapshot --html`
- `--bundle-dir`

问题不在“没有能力”，而在“消费形态分散”：

- 文档页、bundle 页、HTML mock 都能看，但还缺统一的 demo site 心智
- 上层如果要接入，不容易一眼看出哪一层是权威入口
- demo 资产如果不挂进 docs / runbook / tests，就会慢慢变成仓库暗门

## Recommendation

采用 `docs 内置静态 demo 站点 + CLI 一键生成同构 bundle` 的方案。

这是最稳的路径，因为：

1. 复用现有 cockpit snapshot 真值源最多
2. 不引入新的前端构建链和运行依赖
3. 不再发明第二套 dashboard 接口
4. 可同时服务于：
   - 文档演示
   - 前端对齐
   - 值班/产品截图
   - CLI 导出产物

## Alternatives Considered

### Option A: docs 内置静态 demo 站点

优点：

- 成本最低
- 真值源最统一
- 易于测试与落盘
- 适合当前项目节奏

缺点：

- 交互能力有限

### Option B: `docs/archive/legacy_20260428/demos/` 下单独 consumer

优点：

- 更接近真实产品接入

缺点：

- 新增一层消费壳
- 维护面更宽
- 容易和现有 HTML/bundle 走出两套结构

### Option C: 完整 dashboard 页面

优点：

- 产品感最强

缺点：

- 最容易超出本轮范围
- 容易引入新的工具链与维护成本

## Architecture

方案固定为三层：

### 1. Truth Layer

唯一真值继续来自现有治理驾驶舱摘要构建链：

- `task-summary`
- `cockpit --json --compact`
- `cockpit --json --snapshot`

不新增第二套状态对象。

### 2. Export Layer

CLI 保持为唯一导出入口：

- `bos governance cockpit --snapshot`
- `bos governance cockpit --snapshot --html`
- `bos governance cockpit --snapshot --html --output ...`
- `bos governance cockpit --snapshot --html --bundle-dir ...`
- `bos governance cockpit --snapshot --html --bundle-dir ... --bundle-tasks ...`

### 3. Consumption Layer

对外收束成两种正式消费面：

- 仓库内固定 showcase / demo site 页面
- CLI 导出的 HTML bundle

二者必须在信息架构上尽量同构：

- 首页摘要
- 风险分组
- task 卡片
- hero 区
- signals 区
- actions 区

## Information Architecture

### Demo Site Index

首页承担“总览页”职责，包含：

- Summary header
  - Total Tasks
  - Critical
  - Attention
  - Stable
  - Last Updated
  - Generated At
- Grouped task sections
  - Critical Tasks
  - Attention Tasks
  - Contained Tasks
  - Stable Tasks
- Task cards
  - task id
  - risk
  - concern
  - hero
  - page link

### Task Detail Page

详情页承担“单 task cockpit 页面”职责，包含：

- hero panel
- signals cards
- actions cards
- primary command

## Constraints

- 不引入 JS 构建链
- 不新增运行时服务
- 不新增第二套 dashboard JSON 协议
- 不修改现有治理真值源的语义口径，优先做消费面整合

## Documentation Strategy

需要把 demo site 正式接入下面这些入口：

- `docs/30-user-guides/README.md`
- `docs/30-user-guides/AGENTS.md`
- `docs/30-user-guides/36-governance-cockpit-demo.md`
- `docs/40-operations/hive-sovereignty-runbook.md`

## Testing Strategy

测试分三层：

1. Unit tests
   - cockpit JSON / snapshot / bundle 输出结构
   - showcase 关键内容
2. Docs tests
   - 用户指南、runbook、showcase 路由入口
3. Validation
   - `ruff check`
   - `context_compiler --validate`

## Success Criteria

完成后应满足：

1. 用户不看源码，也能从 docs 找到 cockpit demo site
2. CLI 可以一键生成单页和多 task bundle
3. docs showcase 与 bundle index 信息架构一致
4. 测试能守住治理语义与文档入口
5. 上层前端/产品可直接拿 demo site 作为对齐样板

## Out of Scope

- 真正的前端应用
- 交互式 dashboard
- 新的后端 API
- Web 部署流程

