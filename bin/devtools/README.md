---
Type: Documentation
Status: ACTIVE
Layer: L4-Operations
Version: 2.0.0
Owner: '@Kiro'
Authority: AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: DevTools 工具集使用指南 — 快速上手和常用工具说明
Tags:
  - documentation
  - devtools
  - quick-start
  - guide
---

# DevTools 工具集使用指南

> 💡 **完整导航**: 参见 [AGENTS.md](./AGENTS.md) 获取所有工具的详细说明和目录结构

本文档提供 DevTools 核心工具的快速上手指南。

## 🚀 快速开始

### 最常用的工具

1. **元数据管理** (governance/templates/)
2. **元数据审计** (audit/)
3. **重复元数据修复** (cleanup/)
4. **架构清理** (architecture/)
5. **健康监控** (monitoring/)

---

## 📁 目录结构概览

```
bin/devtools/
├── AGENTS.md                    # 📖 完整导航文档（必读）
├── README.md                    # 本文档（快速上手）
│
├── architecture/                # 架构工具
├── audit/                       # 审计工具
├── cleanup/                     # 清理工具
├── governance/                  # 治理工具（含 templates/ 和 hooks/）
├── monitoring/                  # 监控工具
├── testing/                     # 测试工具
├── rules/                       # 规则工具
├── nks/                         # NKS 工具
├── workspace/                   # 工作空间工具
├── docs_alignment/              # 文档对齐工具
└── automation/                  # 自动化任务
```

详细说明请查看 [AGENTS.md](./AGENTS.md)

---

## 🛠️ 核心工具快速指南

### 1. 元数据模板生成器

**位置**: `governance/templates/generate_metadata.py`

为新文件自动生成符合全息元数据标准的 YAML frontmatter。

#### 基本用法

```bash
# 自动检测并生成元数据
python3 bin/devtools/governance/templates/generate_metadata.py \
  --file tests/unit/organs/D-Execution/test_new_feature.py \
  --output

# 自定义元数据
python3 bin/devtools/governance/templates/generate_metadata.py \
  --file organs/D-Execution/organs/new_orchestrator.py \
  --type organ \
  --layer L3-Execution \
  --summary "新的任务编排器 — 支持动态优先级调度" \
  --output
```

#### 参数说明

| 参数 | 必需 | 说明 |
|------|------|------|
| `--file` | ✅ | 目标文件路径 |
| `--type` | ❌ | 文件类型（自动检测） |
| `--layer` | ❌ | 架构层级（自动检测） |
| `--summary` | ❌ | 一句话摘要 |
| `--output` | ❌ | 写入文件（否则打印） |

---

### 2. 元数据审计工具

**位置**: `audit/metadata_audit.py`

> Canonical strict entrypoint: `python3 bin/metadata_audit.py --strict`

扫描系统中所有文件的元数据完整性，生成审计报告。

#### 基本用法

```bash
# 快速审计（摘要）
python3 bin/devtools/audit/metadata_audit.py

# 详细报告
python3 bin/devtools/audit/metadata_audit.py \
  --report detailed \
  --output .agent/metadata-audit.md

# 审计特定目录
python3 bin/devtools/audit/metadata_audit.py \
  --directory organs/D-Execution
```

---

### 3. 重复元数据修复工具

**位置**: `cleanup/fix_duplicate_metadata.py`

自动检测并修复文件中的重复 YAML frontmatter 块。

#### 基本用法

```bash
# Dry-run 模式（预览）
python3 bin/devtools/cleanup/fix_duplicate_metadata.py --dry-run

# 修复单个文件
python3 bin/devtools/cleanup/fix_duplicate_metadata.py \
  --file path/to/file.py

# 批量修复目录
python3 bin/devtools/cleanup/fix_duplicate_metadata.py \
  --directory organs/D-Execution
```

---

### 4. 架构清理工具

**位置**: `architecture/architecture_cleanup.py`

清理废弃的架构组件，整合重复结构。

#### 基本用法

```bash
# Dry-run 模式
python3 bin/devtools/architecture/architecture_cleanup.py --dry-run

# 执行清理
python3 bin/devtools/architecture/architecture_cleanup.py --execute

# 生成架构审查报告
python3 bin/devtools/architecture/architecture_review.py \
  --output architecture-review.md
```

---

### 5. 健康监控仪表板

**位置**: `monitoring/health_dashboard.py`

实时监控系统健康状态（TUI 界面）。

#### 基本用法

```bash
# 启动仪表板
python3 bin/devtools/monitoring/health_dashboard.py

# 查看 NKS 状态
python3 bin/devtools/monitoring/nks_dashboard.py
```

---

### 6. 智能测试运行器

**位置**: `testing/smart_test_runner.py`

基于 NKS SmartTestSelector 的智能测试选择。

#### 基本用法

```bash
# 运行智能测试
python3 bin/devtools/testing/smart_test_runner.py --changed-files

# Arena 测试
python3 bin/devtools/testing/arena_engine.py --config arena.yaml
```

---

### 7. 规则编译器

**位置**: `rules/compile_rules.py`

编译 L2-Law 规则文件，生成规则矩阵。

#### 基本用法

```bash
# 编译规则
python3 bin/devtools/rules/compile_rules.py \
  --input nucleus/Z-Core/L2-Law/ \
  --output rule_matrix.json

# 验证规则
python3 bin/devtools/rules/rule_validator.py --check-all
```

---

### 8. 工作空间映射器

**位置**: `workspace/workspace_mapper.py`

扫描和映射工作空间，建立认知图谱。

#### 基本用法

```bash
# 映射工作空间
python3 bin/devtools/workspace/workspace_mapper.py \
  --root ~/Workspace \
  --output workspace_map.json
```

---

## 📋 常见工作流程

### 场景 1: 创建新的测试文件

```bash
# 1. 创建文件
touch tests/unit/organs/D-Execution/test_priority_scheduler.py

# 2. 生成元数据
python3 bin/devtools/governance/templates/generate_metadata.py \
  --file tests/unit/organs/D-Execution/test_priority_scheduler.py \
  --summary "优先级调度器单元测试 — 动态优先级调整、任务抢占" \
  --output

# 3. 编写测试代码
vim tests/unit/organs/D-Execution/test_priority_scheduler.py

# 4. 提交（自动验证元数据）
git add tests/unit/organs/D-Execution/test_priority_scheduler.py
git commit -m "test: add priority scheduler unit tests"
```

### 场景 2: 每周元数据审计

```bash
# 1. 运行审计
python3 bin/devtools/audit/metadata_audit.py \
  --report weekly \
  --output .agent/reports/metadata-audit-weekly.md

# 2. 查看报告
cat .agent/reports/metadata-audit-weekly-2026-03-07.md

# 3. 修复发现的问题
python3 bin/devtools/cleanup/fix_duplicate_metadata.py --dry-run
```

### 场景 3: 架构清理

```bash
# 1. 审查架构
python3 bin/devtools/architecture/architecture_review.py \
  --output architecture-review.md

# 2. Dry-run 清理
python3 bin/devtools/architecture/architecture_cleanup.py --dry-run

# 3. 执行清理
python3 bin/devtools/architecture/architecture_cleanup.py --execute

# 4. 验证
python3 -m pytest tests/unit/ -q
```

---

## 🔧 Git Hooks 配置

DevTools 提供了多个 Git hooks，位于 `governance/hooks/`：

### 安装 Hooks

```bash
# 方法 1: 配置 Git hooks 路径
git config core.hooksPath .githooks

# 方法 2: 手动链接
ln -s ../../bin/devtools/governance/hooks/yaml_metadata_hook.py \
  .git/hooks/pre-commit
```

### 可用的 Hooks

- `yaml_metadata_hook.py` — 元数据验证
- `check_hardcoded_paths.py` — 硬编码路径检查
- `code_quality_hook.py` — 代码质量检查
- `check_no_db.sh` — 数据库文件检查
- `check_no_logs.sh` — 日志文件检查
- `check_no_temp.sh` — 临时文件检查

---

## 🎯 快速命令索引

| 任务 | 命令 |
|------|------|
| 生成元数据 | `python3 bin/devtools/governance/templates/generate_metadata.py --file <file> --output` |
| 审计元数据 | `python3 bin/devtools/audit/metadata_audit.py` |
| 修复重复元数据 | `python3 bin/devtools/cleanup/fix_duplicate_metadata.py --dry-run` |
| 架构清理 | `python3 bin/devtools/architecture/architecture_cleanup.py --dry-run` |
| 健康监控 | `python3 bin/devtools/monitoring/health_dashboard.py` |
| 智能测试 | `python3 bin/devtools/testing/smart_test_runner.py` |
| 编译规则 | `python3 bin/devtools/rules/compile_rules.py` |
| 工作空间映射 | `python3 bin/devtools/workspace/workspace_mapper.py` |

---

## 📚 更多文档

- **完整导航**: [AGENTS.md](./AGENTS.md) — 所有工具的详细说明
- **治理工具**: [governance/AGENTS.md](./governance/AGENTS.md) — 治理工具详细文档
- **文档对齐**: [docs_alignment/README.md](./docs_alignment/README.md) — 文档对齐工具
- **全局导航**: [../../AGENTS.md](../../AGENTS.md) — 项目全局导航
- **元数据标准**: `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md`

---

## 🐛 故障排除

### 问题 1: 工具找不到模块

```bash
# 确保在项目根目录运行
cd /path/to/SharedBrain
python3 bin/devtools/...
```

### 问题 2: 权限问题

```bash
# 给脚本添加执行权限
chmod +x bin/devtools/automation/cron/daily_cleanup.sh
```

### 问题 3: Python 版本不匹配

```bash
# 检查 Python 版本（需要 3.13）
python3 --version

# 使用正确的 Python
python3.13 bin/devtools/...
```

---

## 🤝 贡献指南

添加新工具时：

1. 在相应目录下创建工具脚本
2. 添加完整的 YAML frontmatter 元数据
3. 更新 `AGENTS.md` 和本 `README.md`
4. 添加使用示例和测试
5. 提交 PR

---

**维护者**: @Kiro  
**最后更新**: 2026-03-07  
**版本**: 2.0.0  
**完整文档**: [AGENTS.md](./AGENTS.md)
