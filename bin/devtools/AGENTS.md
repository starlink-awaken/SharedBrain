---
Type: LeafNavigator
Layer: L1
Domain: devtools
Status: ACTIVE
Updated: 2026-03-12
Authority: AGENTS.md
Compiled-From: []
Keywords: [devtools, tools, automation, governance, testing, monitoring]
---

# 🛠️ DevTools — 开发工具集导航

## ⚡ 快查

> 需要什么工具？从这里开始：

- 架构清理/审查 → `architecture/`
- 元数据审计/验证 → `audit/`
- 代码清理/迁移 → `cleanup/`
- 治理/合规检查 → `governance/`
- 监控/仪表板 → `monitoring/`
- 测试工具 → `testing/`
- 规则编译/验证 → `rules/`
- NKS 工具 → `nks/`
- 工作空间管理 → `workspace/`
- 文档对齐检查 → `docs_alignment/`
- 自动化任务 → `automation/`

## 🗺️ 位置与职责

> DevTools 是 SharedBrain B-OS 的开发工具集，提供架构治理、代码质量、元数据管理、监控测试等全方位开发支持工具。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `bin/devtools/architecture/` | 架构清理、整合、审查 | 清理废弃架构、整合模块、生成审查报告 |
| `bin/devtools/audit/` | 元数据审计、文件验证 | 定期检查元数据完整性、验证文件结构 |
| `bin/devtools/cleanup/` | 代码清理、临时文件、迁移 | 清理废弃文件、临时文件、数据库迁移 |
| `bin/devtools/governance/` | 架构合规、ADR、Git hooks | 检查合规性、管理 ADR、扫描硬编码 |
| `bin/devtools/monitoring/` | 健康监控、NKS 监控、影响追踪 | 查看系统健康、监控 NKS、追踪变更影响 |
| `bin/devtools/testing/` | 智能测试、Arena 对抗测试 | 智能测试选择、变更相关测试 |
| `bin/devtools/rules/` | 规则编译、验证、数据模型 | 编译 L2-Law 规则、验证一致性 |
| `bin/devtools/nks/` | NKS 性能测试、MCP Swarm | NKS 基准测试、Avatar Swarm 管理 |
| `bin/devtools/workspace/` | 工作空间映射、认知节点 | 扫描工作空间、注册认知节点 |
| `bin/devtools/docs_alignment/` | 文档对齐检查 | 验证文档与代码同步 |
| `bin/devtools/automation/` | 定时任务、自动化脚本 | 配置定时任务、自动化工作流 |

---

## 📁 目录结构与职责

### 1. architecture/ — 架构工具
**职责**: 架构清理、整合、审查工具

**何时使用**:
- 需要清理废弃的架构组件
- 整合重复的架构模块
- 生成架构审查报告
- 验证架构合规性

**主要工具**:
- `architecture_cleanup.py` — 架构清理主入口
- `architecture_consolidation.py` — 架构整合工具
- `architecture_review.py` — 架构审查工具
- `cleanup_package/` — 架构清理 Python 包（完整模块）

**使用示例**:
```bash
# 运行架构清理
python3 bin/devtools/architecture/architecture_cleanup.py --dry-run

# 生成架构审查报告
python3 bin/devtools/architecture/architecture_review.py --output report.md
```

---

### 2. audit/ — 审计工具
**职责**: 元数据审计、文件结构验证

**何时使用**:
- 定期检查元数据完整性
- 验证文件结构合规性
- 生成审计报告

**主要工具**:
- `metadata_audit.py` — 元数据审计工具

**使用示例**:
```bash
# 快速审计
python3 bin/devtools/audit/metadata_audit.py

# 详细报告
python3 bin/devtools/audit/metadata_audit.py --report detailed --output audit.md
```

---

### 3. cleanup/ — 清理工具
**职责**: 代码清理、临时文件清理、数据库迁移

**何时使用**:
- 清理废弃文件和兼容层
- 清理临时文件和日志
- 完成数据库迁移
- 修复重复元数据
- 移除无效目录

**主要工具**:
- `cleanup_compatibility_layers.py` — 清理兼容层
- `cleanup_deprecated_files.py` — 清理废弃文件
- `cleanup_temp.py` — 清理临时文件
- `complete_database_migration.py` — 完成数据库迁移
- `fix_duplicate_metadata.py` — 修复重复元数据
- `remove_invalid_organ_directories.py` — 移除无效 Organ 目录
- `rotate_logs.py` — 日志轮转
- `cleanup_config.yaml` — 清理配置文件

**使用示例**:
```bash
# 修复重复元数据
python3 bin/devtools/cleanup/fix_duplicate_metadata.py --dry-run

# 清理临时文件
python3 bin/devtools/cleanup/cleanup_temp.py

# 日志轮转
python3 bin/devtools/cleanup/rotate_logs.py --days 30
```

---

### 4. governance/ — 治理工具
**职责**: 架构合规、元数据治理、ADR 管理、Git hooks

**何时使用**:
- 检查架构合规性
- 管理 ADR 决策记录
- 执行 Authority 链验证
- 扫描硬编码路径
- 检查命名规范
- 同步 SSOT
- 配置 Git hooks

**主要工具**:
- `adr_manager.py` — ADR 管理器
- `architecture_compliance.py` — 架构合规检查
- `architecture_validator.py` — 架构验证器
- `authority_chain_enforcer.py` — Authority 链执行器
- `compliance_dashboard.py` — 合规仪表板
- `debt_prioritizer.py` — 技术债优先级排序
- `doc_state_updater.py` — 文档状态更新器
- `fix_hardcoded_paths.py` — 硬编码路径修复
- `fix_metadata_comprehensive.py` — 综合元数据修复
- `governance.py` — 治理主模块
- `migration_assistant.py` — 迁移助手
- `orchestrator.py` — 治理编排器
- `pre_commit_hook.py` — Pre-commit Hook
- `scan_hardcoded_paths.py` — 硬编码路径扫描
- `scan_naming_conventions.py` — 命名规范扫描
- `sync_ssot.py` — SSOT 同步工具

**子目录**:
- `templates/` — 元数据模板生成器
- `hooks/` — Git hooks 集合
- `auditors/` — 审计器模块
- `dashboard/` — 仪表板模块
- `fixers/` — 修复器模块
- `scanners/` — 扫描器模块

**使用示例**:
```bash
# 生成元数据模板
python3 bin/devtools/governance/templates/generate_metadata.py \
  --file test_new.py --output

# 扫描硬编码路径
python3 bin/devtools/governance/scan_hardcoded_paths.py

# 检查架构合规性
python3 bin/devtools/governance/architecture_compliance.py --report
```

**详细文档**: 参见 `governance/AGENTS.md`

---

### 5. monitoring/ — 监控工具
**职责**: 系统健康监控、NKS 监控、影响追踪

**何时使用**:
- 查看系统健康状态
- 监控 NKS 性能
- 追踪变更影响

**主要工具**:
- `health_dashboard.py` — 健康监控仪表板（TUI）
- `nks_dashboard.py` — NKS 仪表板
- `impact_tracker.py` — 影响追踪器

**使用示例**:
```bash
# 启动健康仪表板
python3 bin/devtools/monitoring/health_dashboard.py

# 查看 NKS 状态
python3 bin/devtools/monitoring/nks_dashboard.py
```

---

### 6. testing/ — 测试工具
**职责**: 智能测试运行、Arena 测试引擎

**何时使用**:
- 运行智能测试选择
- 执行 Arena 对抗测试
- 基于变更运行相关测试

**主要工具**:
- `smart_test_runner.py` — 智能测试运行器（基于 NKS）
- `arena_engine.py` — Arena 测试引擎

**使用示例**:
```bash
# 智能测试运行
python3 bin/devtools/testing/smart_test_runner.py --changed-files

# Arena 测试
python3 bin/devtools/testing/arena_engine.py --config arena.yaml
```

---

### 7. rules/ — 规则工具
**职责**: 规则编译、验证、数据模型

**何时使用**:
- 编译 L2-Law 规则文件
- 验证规则一致性
- 生成规则矩阵

**主要工具**:
- `compile_rules.py` — 规则编译器
- `rule_models.py` — 规则数据模型
- `rule_validator.py` — 规则验证器

**使用示例**:
```bash
# 编译规则
python3 bin/devtools/rules/compile_rules.py \
  --input nucleus/Z-Core/L2-Law/ \
  --output rule_matrix.json

# 验证规则
python3 bin/devtools/rules/rule_validator.py --check-all
```

---

### 8. nks/ — NKS 工具
**职责**: NKS 性能测试、MCP Avatar Swarm 管理

**何时使用**:
- 测试 NKS 性能
- 管理 MCP Avatar Swarm
- 基准测试

**主要工具**:
- `benchmark_nks.py` — NKS 性能基准测试
- `mcp_avatar_swarm_tools.py` — MCP Avatar Swarm 工具

**使用示例**:
```bash
# NKS 基准测试
python3 bin/devtools/nks/benchmark_nks.py --iterations 1000

# Swarm 管理
python3 bin/devtools/nks/mcp_avatar_swarm_tools.py --status
```

---

### 9. workspace/ — 工作空间工具
**职责**: 工作空间映射、认知节点注册

**何时使用**:
- 扫描和映射工作空间
- 注册认知节点
- 建立项目认知图谱

**主要工具**:
- `workspace_mapper.py` — 工作空间映射器
- `register_cognitive_nodes.py` — 认知节点注册器

**使用示例**:
```bash
# 映射工作空间
python3 bin/devtools/workspace/workspace_mapper.py \
  --root ~/Workspace --output workspace_map.json

# 注册认知节点
python3 bin/devtools/workspace/register_cognitive_nodes.py
```

---

### 10. docs_alignment/ — 文档对齐工具
**职责**: 检查文档与实现的一致性

**何时使用**:
- 验证文档与代码同步
- 生成文档差异报告
- 提取文档和实现信息

**主要工具**:
- `cli.py` — 命令行接口
- `diff_analyzer.py` — 差异分析器
- `doc_extractor.py` — 文档提取器
- `impl_scanner.py` — 实现扫描器

**使用示例**:
```bash
# 检查文档对齐
python3 bin/devtools/docs_alignment/cli.py check --module organs/D-Execution
```

**详细文档**: 参见 `docs_alignment/README.md`

---

### 11. automation/ — 自动化任务
**职责**: 定时任务、自动化脚本

**何时使用**:
- 配置定时清理任务
- 设置自动化工作流

**主要工具**:
- `cron/daily_cleanup.sh` — 每日清理任务

**使用示例**:
```bash
# 配置 cron 任务
crontab -e
# 添加: 0 2 * * * /path/to/bin/devtools/automation/cron/daily_cleanup.sh
```

---

## 🔗 依赖关系

**依赖于**:
- Python 3.13
- 核心模块: `nucleus/`, `organs/`
- 配置文件: `config/`

**被依赖于**:
- 开发者日常工作流
- CI/CD 流水线
- Git hooks
- 定时任务

**对外接口**:
- CLI 命令行工具
- Python 模块导入
- Shell 脚本

## ✍️ 操作规范

### 目录命名规范

- 工具目录: `kebab-case/`（连字符格式）
- Python 文件: `snake_case.py`
- 配置 YAML: `*.yaml`
- Shell 脚本: `*.sh`

### 元数据要求

每个工具文件必须包含 frontmatter 元数据：

```yaml
---
Type: [LeafNavigator|TaskRunner|...]
Layer: L1
Domain: devtools
Status: ACTIVE|DEPRECATED
Updated: YYYY-MM-DD
Authority: AGENTS.md|...
Keywords: [...]
---
```

### 新增工具规范

1. 创建工具目录或文件
2. 添加 frontmatter 元数据
3. 更新 AGENTS.md 路由表
4. 更新 `Updated:` 字段

### 约束

1. 不得删除或修改其他工具的核心功能
2. 新增工具需在 AGENTS.md 中登记
3. 所有工具路径使用相对路径

---

## ✅ 验证与测试

```bash
# 验证工具可用性
python3 -c "import sys; sys.path.insert(0, 'bin/devtools'); import governance"

# 运行治理工具测试
python3 -m pytest bin/devtools/governance/tests/ -v

# 检查所有工具的元数据
python3 bin/devtools/audit/metadata_audit.py --directory bin/devtools
```

---

## 📚 文档位置

- 使用指南: `bin/devtools/README.md`
- 治理工具详细文档: `bin/devtools/governance/AGENTS.md`
- 文档对齐工具: `bin/devtools/docs_alignment/README.md`
- 全局导航: `AGENTS.md`
- 元数据标准: `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md`
- DevTools 系列: `bin/devtools/*/AGENTS.md`
| 元数据标准 | `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md` |

---

## 🔄 如何更新本文件

新增/删除工具目录时同步**目录结构与职责**章节；更新 `Updated:` 字段（`YYYY-MM-DD`）。

---

## 🎯 常见任务快速索引

| 任务 | 工具 | 命令 |
|------|------|------|
| 补充元数据 | governance/templates | `python3 bin/devtools/governance/templates/generate_metadata.py --file <file> --output` |
| 审计元数据 | audit | `python3 bin/devtools/audit/metadata_audit.py` |
| 修复重复元数据 | cleanup | `python3 bin/devtools/cleanup/fix_duplicate_metadata.py --dry-run` |
| 架构清理 | architecture | `python3 bin/devtools/architecture/architecture_cleanup.py --dry-run` |
| 扫描硬编码路径 | governance | `python3 bin/devtools/governance/scan_hardcoded_paths.py` |
| 健康监控 | monitoring | `python3 bin/devtools/monitoring/health_dashboard.py` |
| 智能测试 | testing | `python3 bin/devtools/testing/smart_test_runner.py` |
| 编译规则 | rules | `python3 bin/devtools/rules/compile_rules.py` |
| 工作空间映射 | workspace | `python3 bin/devtools/workspace/workspace_mapper.py` |
| 文档对齐检查 | docs_alignment | `python3 bin/devtools/docs_alignment/cli.py check` |

---

**维护者**: @Kiro  
**最后更新**: 2026-03-12
**版本**: 2.1.0
