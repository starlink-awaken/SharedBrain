---
Type: DomainNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Domain: docs
Module: 90-internal
Summary: Navigator and operating guide for internal governance, ADR, debt, and report documents.
Compiled-From:
- docs/README.md
- docs/90-internal/README.md
Keywords:
- internal
- ADR
- architecture-decision
- debt
- retrospective
- 90-internal
---

## 0. 形式化摘要 ≝

```logic
Document(InternalGovernanceNavigator) :
    Define(Goal)    : 为 docs/90-internal/ 提供内部治理文档导航与访问边界
    Define(Scope)   : ADR、技术债、内部计划、报告、回顾与组织规范
□ (Internal_Navigation_Clear ↔ Core_team_members_and_agents_can_enter_the_correct_internal_surface_deliberately)
Constraint: "[!!] Internal navigators must make access boundaries and governance intent explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务明确需要进入内部治理文档域时，先使用本页确定正确入口与边界。
>
> **使用时机**:
> 1. 需要在 ADR、技术债、reports、plans 之间定位时
> 2. 需要确认哪些内容属于 internal-only governance docs 时
>
> **禁止行为**:
> - 不要在未被明确要求时默认深入 internal 治理文档域



# 🔒 docs/90-internal/ — Internal Governance Navigator

## ⚡ 快查

- 新增架构决策记录 → `ADR-{序号}-{描述}.md`（见命名规范）
- 记录技术债务 → `tech-debt-register.md` 或对应文件
- 复盘/回顾文档 → `retrospectives/`
- ⚠️ ADR 一旦状态为 Accepted 不可删除，只能 Supersede

## 🗺️ 位置与职责

> `docs/90-internal/` 存放内部治理制品：架构决策记录（ADR）、技术债登记册、
> 存档文档、计划与报告。**本目录仅供核心团队使用，不对外公开。**

**访问原则**：除非明确被要求，AI Agent 应跳过此目录。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `governance/` | 治理制品根目录 | 所有 ADR / 债务登记工作 |
| `governance/adr/` | 架构决策记录（ADR）| 记录 / 查阅架构决策 |
| `governance/debt/` | 技术债登记册 | 登记 / 追踪技术债 |
| `governance/reports/` | 治理报告 | 查阅治理报告 |
| `governance/README.md` | 治理目录索引 | 治理工作入口 |
| `plans/` | 内部计划文档 | 查阅内部规划 |
| `reports/` | 内部报告 | 查阅历史报告 |
| `91-organization-guide.md` | 组织结构指南 | 了解内部组织方式 |
| `README.md` | 本目录索引 | 第一入口 |

## ✍️ 操作规范

### 命名规范

#### ADR（架构决策记录）
```
governance/adr/ADR-{NNN}-{kebab-case-title}.md
```
示例：`ADR-001-adopt-microkernel-architecture.md`

ADR 必须包含以下四个章节：
```markdown
## Status
[Proposed | Accepted | Deprecated | Superseded by ADR-NNN]

## Context
[为什么需要做这个决策？背景是什么？]

## Decision
[我们决定做什么？]

## Consequences
[这个决策带来什么影响？正面 + 负面 + 中性]
```

#### 技术债登记
```
governance/debt/{kebab-case-description}.md
```
或追加至 `governance/debt/01-test-fixes-needed.md`（现有主债务文件）

#### 存档文档
- 移入 `archive/` 时保留原文件名，添加注释说明废弃原因
- 存档文档视为**只读**历史快照

### 约束

- **不对外公开**：本目录内容不得引用至外部文档（`docs/` 其他目录 / `README.md`）
- **ADR 不可修改已接受的决策**：只能新增 ADR 废弃旧的（`Superseded by ADR-NNN`）
- **debt 登记只增不删**：技术债解决后标记为 `RESOLVED`，不删除记录
- **governance/adr/ 目前仅含 README.md**：添加第一个 ADR 时从 `ADR-001` 开始编号

## 🔗 依赖关系

- **引用自**：`docs/README.md`（90-internal 条目，标注"内部团队专用"）
- **无外部依赖**：本目录不被任何测试或 CI 步骤直接检查
- **关联**：`docs/20-architecture/` ← ADR 决策影响架构文档

## ✅ 验证与测试

```bash
# 检查 ADR 命名格式
ls docs/90-internal/governance/adr/

# 验证 ADR 包含必要章节
grep -l "## Status\|## Context\|## Decision\|## Consequences" \
  docs/90-internal/governance/adr/*.md 2>/dev/null

# 检查债务登记册
cat docs/90-internal/governance/debt/01-test-fixes-needed.md
```

**注意**：本目录无自动化测试覆盖，依赖人工审查。

## 📚 文档位置

- **治理根目录**：`docs/90-internal/governance/README.md`
- **ADR 目录**：`docs/90-internal/governance/adr/`（当前含 README 与 ADR 条目）
- **债务登记**：`docs/90-internal/governance/debt/README.md`
- **组织规范**：`docs/90-internal/91-organization-guide.md`
- **父级索引**：`docs/README.md`（90-internal 条目）
- **ADR 参考模板**：见 `docs/90-internal/governance/adr/README.md`

## 🔄 如何更新本文件

新增 ADR/文档类型时同步**路由表**和命名规范；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/AGENTS.md`
