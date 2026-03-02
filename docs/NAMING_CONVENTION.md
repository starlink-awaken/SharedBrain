# Docs 目录命名规范

## 版本
v1.0 - 2026-03-02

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

### 4.2 目录结构优化建议

```
docs/
├── README.md                          # 文档总索引
├── NAMING_CONVENTION.md               # 本文档
│
├── architecture/                      # 架构设计
│   ├── README.md
│   ├── 20-system-architecture.md
│   ├── 21-role-worker-decoupling.md   # 重命名
│   └── 22-rule-matrix-architecture.md # 重命名
│
├── plans/                             # 计划文档
│   ├── README.md
│   ├── 20260301-leviathan-omni-evolution.md      # 重命名
│   ├── 20260302-formal-semantic-compiler.md      # 重命名
│   └── 20260302-intent-metabolism-system.md      # 重命名
│
├── task/                              # 任务文档
│   ├── 20260302-architecture_evolution/
│   └── 20260302-path_fix/
│
├── reference/                         # 参考文档
│   ├── 01-product-overview.md
│   └── project-documentation-summary.md
│
├── user-guides/                       # 用户指南
│   ├── 02-quick-start.md
│   └── 30-user-guide.md
│
├── technical/                         # 技术文档
│   └── 40-developer-guide.md
│
├── operations/                        # 运维文档
│   └── 50-deployment-guide.md
│
└── internal/                          # 内部文档
    ├── DIGESTION_LEDGER.md
    ├── WORKSPACE_COGNITIVE_MAP.md
    └── full_system.hifi.json
```



## 5. 重命名执行计划

### Phase 1: 架构文档重命名

```bash
# 1. 重命名架构文档
mv docs/architecture/ROLE_WORKER_DECOUPLING_ANALYSIS.md \
   docs/architecture/21-role-worker-decoupling.md

# 2. 重命名规则矩阵文档
mv docs/plans/RULE_MATRIX_ARCHITECTURE.md \
   docs/architecture/22-rule-matrix-architecture.md
```

### Phase 2: 计划文档重命名

```bash
# 1. Leviathan 演化计划
mv docs/plans/2026-03-01-Leviathan-Omni-Evolution.md \
   docs/plans/20260301-leviathan-omni-evolution.md

# 2. 形式化语义编译器
mv docs/plans/2026-03-02-Formal-Semantic-Compiler.md \
   docs/plans/20260302-formal-semantic-compiler.md

# 3. 意图代谢系统
mv docs/plans/2026-03-02-Intent-Metabolism-System-Architecture.md \
   docs/plans/20260302-intent-metabolism-system.md
```

### Phase 3: 更新内部引用

需要检查并更新以下位置的文档引用：
- README.md 文件中的链接
- 其他文档中的交叉引用
- 代码注释中的文档链接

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

