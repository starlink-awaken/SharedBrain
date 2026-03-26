---
Type: DomainNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Domain: docs
Module: 50-reference
Summary: Navigator and operating rules for the docs/50-reference reference documentation domain.
Compiled-From:
- docs/README.md
- docs/50-reference/README.md
Keywords:
- reference
- catalog
- API
- devtools
- index
- 50-reference
---

## 0. 形式化摘要 ≝

```logic
Document(ReferenceNavigator) :
    Define(Goal)    : 为 docs/50-reference/ 的稳定参考资料提供导航与操作边界
    Define(Scope)   : 开发者指南、工具目录、标准、技术笔记、技术储备与白皮书
□ (Navigation_Clear ↔ Agents_and_contributors_can_find_the_correct_reference_surface_quickly)
Constraint: "[!!] Reference navigators must point to canonical, relatively stable documentation surfaces"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务需要稳定参考资料，而不是实现细节或阶段计划时，应优先参考本目录导航。
>
> **使用时机**:
> 1. 需要在 `docs/50-reference/` 中定位正确文档时
> 2. 需要区分标准、技术说明、技术储备与白皮书时
>
> **禁止行为**:
> - 不要把技术储备或白皮书内容误表述为当前实现承诺



# 📖 docs/50-reference/ — Reference Documentation Navigator

## ⚡ 快查

- 查看所有开发工具列表 → `52-devtools-catalog.md`
- 新增工具到目录 → 在 `52-devtools-catalog.md` 对应分类下追加
- BOS-URI 能力目录 → `50-reference/` 下 URI 相关文件
- ⚠️ 修改 `52-devtools-catalog.md` 后需更新测试快照

## 🗺️ 位置与职责

> `docs/50-reference/` 存放稳定的技术参考资料：命名规范、技术标准、开发工具目录、
> 深度技术白皮书等。这些文档属于 **Reference 类型**（静态，重大变更时更新），
> 是所有开发者的共同参考基础。

**⚠️ 关键约束**：`52-devtools-catalog.md` 受测试保护——其中 4 个 `##` 章节标题不得修改或删除。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `52-devtools-catalog.md` | 开发工具目录（受测试保护）| 查阅 / 新增开发工具 |
| `51-developer-guide.md` | 开发者指南 | 开发规范 / 工作流程参考 |
| `53-architecture-simplified.md` | 简化版架构说明 | 快速了解架构全貌 |
| `standards/` | 命名规范、编码标准 | 文件命名 / 变量命名 / 代码风格 |
| `standards/01-naming-convention.md` | **权威命名规范** | 所有命名决策的唯一来源 |
| `technical-notes/` | 技术笔记 | 深度技术分析 |
| `technical-reserve/` | 技术储备文档 | 备用技术参考 |
| `whitepapers/` | 技术白皮书 | 深度研究 / 技术决策背景 |
| `README.md` | 本目录索引 | 第一入口 |

## ✍️ 操作规范

### 命名规范

- 文件以两位数字前缀：`50-*.md`, `51-*.md`, `52-*.md`, `53-*.md`
- `standards/` 子目录文件：`01-naming-convention.md`（两位前缀 + kebab-case）
- 白皮书：`whitepapers/{kebab-case-title}.md`

### 🚨 52-devtools-catalog.md — 受保护章节

`tests/unit/test_devtools_catalog.py` 验证该文件包含以下 **精确的 `##` 级标题**：

```
## B-OS Runtime
## Developer Tools
## Governance Tools
## Operations Tools
```

**绝对禁止**：
- ❌ 重命名以上任何一个 `##` 标题
- ❌ 删除以上任何一个 `##` 标题
- ❌ 将 `##` 降级为 `###`

**允许操作**：
- ✅ 在现有 `##` 章节下新增 `###` 子章节
- ✅ 在章节内添加条目
- ✅ 修改章节内的内容描述

添加新工具时，按工具类别放入对应 `##` 章节，并遵循文件内 "Adding a New Devtool" 指引。

### 约束

- Reference 类文档：内容稳定，轻易不改；改动需有明确理由
- `standards/` 内的规范变更需要通知所有相关团队
- 白皮书为历史快照，不需要同步更新
- 禁止在本目录存放 State 类文档（应放 `20-architecture/` 或 `60-api/`）

## 🔗 依赖关系

- **被测试**：`tests/unit/test_devtools_catalog.py` → `52-devtools-catalog.md`（4 个章节标题）
- **被引用**：`docs/README.md` → `standards/01-naming-convention.md`（命名规范权威来源）
- **被引用**：全项目开发者 → `52-devtools-catalog.md`（工具发现）

## ✅ 验证与测试

```bash
# 验证 52-devtools-catalog.md 受保护章节完整性（关键！）
python3 -m pytest tests/unit/test_devtools_catalog.py -v \
  --override-ini="addopts=" --timeout=60

# 手动检查受保护章节
grep "^## " docs/50-reference/52-devtools-catalog.md

# 预期必须包含（顺序不限）：
# ## B-OS Runtime
# ## Developer Tools
# ## Governance Tools
# ## Operations Tools
```

## 📚 文档位置

- **目录索引**：`docs/50-reference/README.md`
- **命名规范**（权威）：`docs/50-reference/standards/01-naming-convention.md`
- **开发工具目录**：`docs/50-reference/52-devtools-catalog.md`
- **开发者指南**：`docs/50-reference/51-developer-guide.md`
- **父级索引**：`docs/README.md`（50-reference 条目）

## 🔄 如何更新本文件

新增参考文档时同步**路由表**；`52-devtools-catalog.md` 变更需同步更新测试快照。更新 `Updated:` 字段。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate docs/50-reference/AGENTS.md`
