---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Domain: docs
Summary: Root navigator and operating guide for the documentation domain.
Compiled-From:
- docs/README.md
Keywords:
- docs
- documentation
- architecture
- guide
- reference
- ADR
- internal
- sections
---

## 0. 形式化摘要 ≝

```logic
Document(DocsDomainNavigator) :
    Define(Goal)    : 为 docs/ 目录提供统一导航、分类边界与操作约束
    Define(Scope)   : overview、strategy、architecture、implementation、guides、operations、reference、api、internal
□ (Docs_Navigation_Clear ↔ Agents_and_contributors_can_enter_the_right_docs_section_quickly)
Constraint: "[!!] Docs navigation must preserve SSOT and route readers to the canonical section for each fact"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务发生在文档域内、但尚未确定应进入哪个分区时，先使用本页做路由。
>
> **使用时机**:
> 1. 需要在 `docs/` 各编号分区间定位正确入口时
> 2. 需要区分 public docs、reference docs 与 internal governance docs 时
>
> **禁止行为**:
> - 不要把同一系统事实复制到多个编号分区里形成多处权威源



# 📚 docs/ — Documentation Domain Navigator

## ⚡ 快查

- 架构设计与协议 → `docs/20-architecture/`
- 执行计划与里程碑 → `docs/25-implementation/milestones/`
- 用户操作手册 → `docs/30-user-guides/`
- 运维/部署文档 → `docs/40-operations/`
- API/URI 参考 → `docs/60-api/`
- 架构决策记录 (ADR) → `docs/90-internal/`
- devtools 工具目录 → `docs/50-reference/52-devtools-catalog.md`

## 🗺️ 位置与职责

> `docs/` 是 SharedBrain B-OS 的文档根目录，采用编号分类法（00–90）组织所有文档，
> 涵盖产品概述、战略规划、架构设计（含协议）、实施指南（含执行计划）、用户手册、运营手册、参考资料、API 规范与内部治理。

**单一事实源（SSOT）原则**：每个系统事实在且仅在一处文档中具有权威性。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `00-overview/` | 产品介绍、快速开始、贡献指南 | 新成员入门 / 获取产品全貌 |
| `10-strategy/` | 愿景、路线图（M1–M4里程碑）、战略决策 | 了解优先级与方向 |
| `20-architecture/` | 系统设计、ADR、RFC、协议规范、白皮书 | 架构决策 / 理解协议 / 理解 B-OS 各层 |
| `25-implementation/` | 活跃实施项目、执行计划与里程碑追踪 | 查看进行中工作 (`active/`) 或里程碑计划 (`milestones/`) |
| `30-user-guides/` | 操作手册、Holo-Swarm 使用指南 | Master/Architect/Avatar 角色操作 |
| `40-operations/` | 部署指南、监控、故障排查手册 | SRE / DevOps 运维操作 |
| `50-reference/` | 命名规范、技术标准、白皮书、深度参考 | 查阅标准 / 命名规范 / 技术深度资料 |
| `60-api/` | B-OS 能力目录、NKS API 参考 | API 集成 / 能力查阅（合同级，变更需 RFC） |
| `90-internal/` | 治理记录、ADR、技术债登记册、历史存档 | 内部核心团队 / 治理工作 |
| `README.md` | 主文档索引（9 个分区速览） | 第一入口，任何文档任务的起点 |

## ✍️ 操作规范

### 命名规范

- **编号目录**（`10-*`, `20-*` 等）内的文件以数字前缀开头：`21-b-os-architecture.md`
- **Process 类文档**（历史快照）使用日期前缀：`YYYYMMDD-{kebab-title}.md`
- **ADR**：`ADR-{NNN}-{kebab-case-title}.md`（存放于 `90-internal/governance/adr/`）
- **README.md**：每个编号目录 **必须** 包含 `README.md`（由 `SectionIndexStep` 强制执行）

### 文档类型

| 类型 | 定义 | 需要同步 | 典型位置 |
|------|------|---------|---------|
| **State** | 当前系统状态，必须与系统演进保持同步 | ✅ 是 | `20-architecture/`, `60-api/`, 活跃路线图 |
| **Reference** | 稳定技术参考，重大变更时更新 | ⚠️ 重大变更时 | `50-reference/`, `30-user-guides/` |
| **Process** | 历史记录，工作快照 | ❌ 否 | `25-implementation/completed/`, 带日期文件 |
| **Internal** | 内部治理，不对外公开 | 🔒 内部维护 | `90-internal/` |

### 约束

- **State 类文档**更新后必须调用 `bump_updated()`（更新 frontmatter 中的 `Updated` 字段）
- **编号目录**缺少 `README.md` 会导致 `SectionIndexStep` 检查失败
- `90-internal/` 内容**不得**暴露给外部消费者
- 权威层级：`L2-Law`（最高）→ `Z-Spore` → `D-Logos` → 本地
- 破坏性 API 变更需要 RFC（`60-api/` 内容为合同级）

### 路由决策树

```
需要添加文档？
├── 架构决策 / 系统设计    → docs/20-architecture/
├── ADR（架构决策记录）   → docs/90-internal/governance/adr/
├── 运维手册 / 部署指南   → docs/40-operations/
├── API 文档              → docs/60-api/{module}/
├── 用户操作手册          → docs/30-user-guides/
├── 技术标准 / 命名规范   → docs/50-reference/standards/
├── 战略规划 / 路线图     → docs/10-strategy/
└── 实施项目记录          → docs/25-implementation/active/ 或 completed/
```

## 🔗 依赖关系

- **被依赖**：`tests/unit/test_devtools_catalog.py` 测试 `50-reference/52-devtools-catalog.md` 的章节完整性
- **被依赖**：`SectionIndexStep`（CI 工具）检查每个编号目录下的 `README.md` 存在性
- **关联**：`docs/90-internal/governance/` ↔ ADR 工作流
- **关联**：`docs/60-api/` ↔ 合同测试（`tests/contracts/`）

## ✅ 验证与测试

```bash
# 检查所有编号目录是否有 README.md
for d in /Volumes/Model/Workspace/SharedBrain/docs/[0-9]*/; do
  [ -f "$d/README.md" ] || echo "MISSING README: $d"
done

# 运行文档相关测试
python3 -m pytest tests/unit/test_devtools_catalog.py -v \
  --override-ini="addopts=" --timeout=60

# 检查 State 类文档的 Updated 字段
grep -r "^Updated:" docs/20-architecture/ docs/60-api/
```

## 📚 文档位置

- **主索引**：`docs/README.md`
- **架构权威**：`docs/20-architecture/21-b-os-architecture.md`
- **当前路线图**：`docs/10-strategy/10-evolution-roadmap-2026.md`
- **命名规范**：`docs/50-reference/standards/01-naming-convention.md`
- **API 参考**：`docs/60-api/nks-api-reference.md`
- **贡献指南**：`docs/00-overview/03-contributing.md`

## 🔄 如何更新本文件

新增文档目录时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate docs/AGENTS.md`
