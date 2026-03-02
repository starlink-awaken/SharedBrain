---
Type: Law
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L2
Constraint: "[!]"
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Summary: Docs 目录命名规范，定义文档和目录的命名规则和格式
Tags:
- naming
- convention
- standard
---

# Docs 目录命名规范

## 版本
v1.0 - 2026-03-02

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Naming_Convention(Asset) :
    Define(File_Naming) : [Number-Name, Date-Name, UPPER_NAME]
    Define(Directory_Naming) : [Date-Task, lower-case-name]
    Validate(Format) ↔ Regex_Match(Pattern)
□ (Naming_Compliant ↔ ∀ asset ∈ VFS: asset.name ∉ Naming_Convention.Invalid_Patterns)
Constraint: "[!!]" (Naming_Standard_Enforcement)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **序号前缀**: 通用文档必须使用序号前缀（01-, 20- 等）。 | MANDATORY |
| **[!!]** | **日期格式**: 日期相关文档必须使用 YYYYMMDD 格式。 | MANDATORY |
| **[!]** | **小写目录**: 功能性目录必须全小写，用连字符分隔。 | MANDATORY |
| **[?]** | **版本跟踪**: 重要文档必须记录版本和更新日期。 | OPTIONAL |

## 命名原则

### 1. 文件命名格式

#### 通用文档
```
<序号>-<名称>.md

示例：
- 01-product-overview.md
- 20-system-architecture.md
- 30-user-guide.md
```

#### 日期相关文档
```
<YYYYMMDD>-<名称>.md

示例：
- 20260302-architecture_evolution.md
- 20260301-leviathan-omni-evolution.md
```

#### 全大写文档（重要文档）
```
<NAME>_<NAME>.md

示例：
- README.md
- IMPLEMENTATION_PLAN.md
- ROLE_WORKER_DECOUPLING_ANALYSIS.md
```

### 2. 目录命名格式

#### 按日期组织的任务目录
```
<YYYYMMDD>-<task_name>/

示例：
- 20260302-architecture_evolution/
- 20260302-path_fix/
```

#### 功能性目录
```
<name>/  (全小写，用连字符分隔)

示例：
- architecture/
- user-guides/
- internal/
```



## 3. 统一命名规范

### 3.1 文档类型与命名规则

| 文档类型 | 命名格式 | 示例 | 说明 |
|---------|---------|------|------|
| 架构设计文档 | `<序号>-<名称>.md` 或 `<NAME>_<NAME>.md` | `20-system-architecture.md` | 序号表示重要性/顺序 |
| 计划文档 | `<YYYYMMDD>-<name>.md` | `20260302-intent-metabolism-system.md` | 日期+描述性名称 |
| 任务目录 | `<YYYYMMDD>-<task_name>/` | `20260302-architecture_evolution/` | 日期+任务名称 |
| 用户指南 | `<序号>-<名称>.md` | `30-user-guide.md` | 按使用顺序编号 |
| 技术文档 | `<序号>-<名称>.md` | `40-developer-guide.md` | 按技术深度编号 |
| 重要文档 | `UPPERCASE_NAME.md` | `README.md`, `IMPLEMENTATION_PLAN.md` | 全大写表示重要性 |
| 内部文档 | `UPPERCASE_NAME.md` | `DIGESTION_LEDGER.md` | 系统内部使用 |

### 3.2 序号分配规则

```
00-09: 产品概述、快速开始
10-19: 基础概念、术语
20-29: 架构设计
30-39: 用户指南
40-49: 开发指南
50-59: 运维部署
60-69: API 参考
70-79: 故障排查
80-89: 最佳实践
90-99: 附录、索引
```

### 3.3 命名风格规则

#### 文件名
- 使用小写字母
- 单词间用连字符 `-` 分隔
- 避免使用下划线（除非是全大写文档）
- 日期格式：`YYYYMMDD`（无分隔符）

#### 目录名
- 使用小写字母
- 单词间用连字符 `-` 分隔
- 功能性目录：描述性名称（如 `architecture/`, `user-guides/`）
- 任务目录：日期前缀（如 `20260302-task-name/`）

### 3.4 特殊文档命名

| 文档用途 | 命名 | 位置 |
|---------|------|------|
| 目录索引 | `README.md` | 每个目录根 |
| 实施计划 | `IMPLEMENTATION_PLAN.md` | 任务目录根 |
| 命名规范 | `NAMING_CONVENTION.md` | docs 根目录 |
| 变更日志 | `CHANGELOG.md` | 项目根目录 |
| 贡献指南 | `CONTRIBUTING.md` | 项目根目录 |



## 4. 需要重命名的文件

### 4.1 当前不符合规范的文件

| 当前文件名 | 建议新文件名 | 理由 |
|-----------|-------------|------|
| `ROLE_WORKER_DECOUPLING_ANALYSIS.md` | `21-role-worker-decoupling.md` | 架构文档应使用序号+小写 |
| `2026-03-01-Leviathan-Omni-Evolution.md` | `20260301-leviathan-omni-evolution.md` | 日期格式统一，名称小写 |
| `2026-03-02-Formal-Semantic-Compiler.md` | `20260302-formal-semantic-compiler.md` | 日期格式统一，名称小写 |
| `2026-03-02-Intent-Metabolism-System-Architecture.md` | `20260302-intent-metabolism-system.md` | 日期格式统一，名称简化 |
| `RULE_MATRIX_ARCHITECTURE.md` | `22-rule-matrix-architecture.md` | 架构文档应使用序号 |

### 4.2 目录结构（新版 - 2026-03-02）

```
docs/
├── README.md                          # 文档总索引
├── NAMING_CONVENTION.md               # 本文档
├── MIGRATION_GUIDE.md                 # 迁移指南
│
├── 00-overview/                       # 📖 项目概览
│   ├── README.md
│   ├── product-overview.md
│   └── quick-start.md
│
├── 10-strategy/                       # 🎯 战略层
│   ├── README.md
│   ├── vision/                        # 产品愿景
│   ├── roadmap/                       # 产品路线图
│   │   ├── 20260301-leviathan-omni-evolution.md
│   │   ├── 20260302-formal-semantic-compiler.md
│   │   └── 20260302-intent-metabolism-system.md
│   └── decisions/                     # 战略决策记录
│
├── 20-architecture/                   # 🏗️  架构层
│   ├── README.md
│   ├── system/                        # 系统架构
│   │   ├── 20-system-architecture.md
│   │   └── 22-rule-matrix-architecture.md
│   ├── domain/                        # 领域架构
│   │   └── 21-role-worker-decoupling.md
│   └── adr/                           # 架构决策记录
│
├── 30-implementation/                 # 🔨 实施层
│   ├── README.md
│   ├── active/                        # 进行中的项目
│   │   └── 20260302-role-worker-decoupling/
│   ├── completed/                     # 已完成的项目
│   │   ├── 20260302-architecture-evolution/
│   │   └── 20260302-path-fix/
│   └── templates/                     # 任务模板
│
├── 40-operations/                     # ⚙️  运维层
│   ├── README.md
│   ├── deployment/                    # 部署指南
│   │   └── 50-deployment-guide.md
│   ├── monitoring/                    # 监控配置
│   └── troubleshooting/               # 故障排查
│
├── 50-reference/                      # 📚 参考层
│   ├── README.md
│   ├── api/                           # API 文档
│   ├── technical/                     # 技术文档
│   │   └── 40-developer-guide.md
│   ├── guides/                        # 用户指南
│   │   └── 30-user-guide.md
│   ├── glossary/                      # 术语表
│   └── project-documentation-summary.md
│
└── 90-internal/                       # 🔒 内部文档
    ├── README.md
    ├── DIGESTION_LEDGER.md
    ├── WORKSPACE_COGNITIVE_MAP.md
    └── full_system.hifi.json
```

### 4.3 旧目录结构（已废弃，保留用于过渡）

```
docs/
├── architecture/          → 20-architecture/system/
├── plans/                 → 10-strategy/roadmap/
├── task/                  → 30-implementation/
├── operations/            → 40-operations/deployment/
├── technical/             → 50-reference/technical/
├── user-guides/           → 00-overview/ + 50-reference/guides/
├── reference/             → 00-overview/ + 50-reference/
└── internal/              → 90-internal/
```



## 5. 重命名执行计划

### ✅ Phase 1: 目录结构重组（已完成 - 2026-03-02）

采用分层信息架构，创建新的目录结构：

```bash
# 创建新目录结构
docs/
├── 00-overview/          # 项目概览
├── 10-strategy/          # 战略层
├── 20-architecture/      # 架构层
├── 30-implementation/    # 实施层
├── 40-operations/        # 运维层
├── 50-reference/         # 参考层
└── 90-internal/          # 内部文档
```

### ✅ Phase 2: 文件迁移（已完成 - 2026-03-02）

所有文件已复制到新位置，旧文件保留：

```bash
# 架构文档迁移
architecture/ → 20-architecture/system/ + 20-architecture/domain/

# 战略规划迁移
plans/ → 10-strategy/roadmap/

# 实施项目迁移
task/ → 30-implementation/active/ + 30-implementation/completed/

# 其他文档迁移
operations/ → 40-operations/deployment/
technical/ → 50-reference/technical/
user-guides/ → 00-overview/ + 50-reference/guides/
reference/ → 00-overview/ + 50-reference/
internal/ → 90-internal/
```

### 🔄 Phase 3: 更新引用和符号链接（进行中）

需要完成的任务：
- [x] 更新 docs/README.md 主索引
- [x] 更新 NAMING_CONVENTION.md
- [ ] 创建符号链接（旧路径 → 新路径）
- [ ] 更新文档内部的相对路径引用

### ⏳ Phase 4: 验证和清理（待执行）

需要检查并更新以下位置的文档引用：
- [ ] 验证所有链接可访问
- [ ] 检查文档引用是否正确
- [ ] 团队培训和通知
- [ ] 收集反馈
- [ ] 3-6 个月后清理旧目录

## 6. 维护规则

### 6.1 新文档创建检查清单

创建新文档时，确保：
- [ ] 文件名符合命名规范
- [ ] 放置在正确的目录
- [ ] 在目录的 README.md 中添加索引
- [ ] 添加文档元数据（版本、日期、作者）
- [ ] 使用正确的 Markdown 格式

### 6.2 文档元数据模板

```markdown
---
title: 文档标题
version: v1.0
date: 2026-03-02
author: 作者名称
status: draft | review | approved
---
```

### 6.3 定期审查

- 每月审查一次文档命名
- 清理过期或重复的文档
- 更新文档索引
- 检查断链

## 7. 工具支持

### 7.1 命名验证脚本

```python
# scripts/validate_doc_naming.py
import os
import re

def validate_filename(filename):
    """验证文件名是否符合规范"""
    patterns = [
        r'^\d{2}-[a-z-]+\.md$',           # 序号格式
        r'^\d{8}-[a-z-]+\.md$',           # 日期格式
        r'^[A-Z_]+\.md$',                 # 全大写格式
        r'^README\.md$',                  # README
    ]
    return any(re.match(p, filename) for p in patterns)
```

### 7.2 批量重命名脚本

```bash
# scripts/rename_docs.sh
#!/bin/bash
# 批量重命名文档以符合规范
```

---

**最后更新**：2026-03-02  
**维护者**：克里斯 (Chris) - 架构师  
**版本**：v1.0

