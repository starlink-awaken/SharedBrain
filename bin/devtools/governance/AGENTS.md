---
Type: LeafNavigator
Layer: L3
Domain: bin
Module: devtools/governance
Status: ACTIVE
Updated: 2026-03-07
Authority: 4
Compiled-From: []
Keywords: [governance, validate, check, compliance, frontmatter, naming, scripts]
---

# ⚖️ bin/devtools/governance — 治理与合规工具集

## ⚡ 快查

- 新增治理检查脚本 → 命名为 `validate_*.py` 或 `check_*.py`
- 合规性验证 → `governance_check.py` / `governance-check.py`
- AGENTS.md 验证 → `context_compiler.py --validate`
- 文件模板 → 见本文件 **操作规范** 节

## 🗺️ 位置与职责

> `bin/devtools/governance/` 是 B-OS 所有**架构合规检查、ADR 管理、技术债追踪和权威审计**工具的叶级目录。所有工具均可通过 `bin/bos-dev` 或直接执行调用，结果输出到 stdout 或写入 `analysis/analysis/logs/`。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `governance.py` | 主治理合规检查器（`bos-dev check` 的核心） | 运行整体治理检查时 |
| `architecture_compliance.py` | 架构结构验证（目录结构、层级合规） | 验证架构合规性时 |
| `adr_manager.py` | ADR（架构决策记录）管理器 | 创建、列出、查询 ADR 时 |
| `debt_prioritizer.py` | 技术债追踪与优先级排序 | 评估和管理技术债时 |
| `architecture_validator.py` | 架构规则验证器 | 深度架构规则验证时 |
| `compliance_dashboard.py` | 合规状态仪表板 | 可视化合规状态时 |
| `pre_commit_hook.py` | Pre-commit 治理钩子 | 修改提交前治理检查时 |
| `migration_assistant.py` | 架构迁移辅助工具 | 执行架构迁移时 |
| `scan_naming_conventions.py` | 命名规范扫描器 | 检查命名规范合规时 |
| `fix_hardcoded_paths.py` | 硬编码路径修复工具 | 修复硬编码路径违规时 |
| `fix_metadata_comprehensive.py` | 综合元数据修复工具 | 批量修复元数据问题时 |
| `orchestrator.py` | 治理工具编排器 | 协调多个治理检查时 |
| `auditors/authority_auditor.py` | Authority 字段审计（`bos-dev audit`） | 审计权威链完整性时 |
| `auditors/action_auditor.py` | 操作审计日志 | 审计系统操作记录时 |
| `auditors/policy_auditor.py` | 策略合规审计 | 验证策略执行时 |
| `scanners/metadata_scanner.py` | 元数据字段扫描器 | 扫描缺失/错误元数据时 |
| `scanners/organs_metadata_scanner.py` | Organ 元数据专项扫描 | 扫描 organ 元数据合规时 |
| `scanners/structure_scanner.py` | 目录结构扫描器 | 验证目录结构规范时 |
| `scanners/entropy_scanner.py` | 代码熵值扫描器 | 检测代码复杂度/混乱度时 |
| `scanners/impact_scanner.py` | 变更影响扫描器 | 评估变更波及范围时 |
| `scanners/path_scanner.py` | 路径合规扫描器 | 扫描路径规范违规时 |
| `scanners/code_quality_scanner.py` | 代码质量扫描器 | 代码质量检查时 |
| `fixers/metadata_fixer.py` | 元数据自动修复器 | 自动修复元数据问题时 |
| `fixers/format_fixer.py` | 格式自动修复器 | 自动格式化代码时 |
| `fixers/code_quality_fixer.py` | 代码质量自动修复器 | 自动修复质量问题时 |
| `dashboard/` | 治理仪表板 Web 服务（`server.py`） | 运行治理 Web 仪表板时 |
| `data/audit_log.json` | 审计日志持久化存储 | 查阅历史审计记录时 |
| `tests/` | 治理工具自身测试套件 | 运行或新增治理工具测试时 |

## ✍️ 操作规范

### 命名规范

| 类型 | 模式 | 示例 |
|------|------|------|
| 工具脚本 | `{verb}_{noun}.py` | `scan_naming_conventions.py`, `fix_hardcoded_paths.py` |
| 管理器 | `{noun}_manager.py` | `adr_manager.py` |
| 审计器 | `{noun}_auditor.py` | `authority_auditor.py`, `policy_auditor.py` |
| 扫描器 | `{noun}_scanner.py` | `metadata_scanner.py`, `entropy_scanner.py` |
| 修复器 | `{noun}_fixer.py` | `metadata_fixer.py`, `format_fixer.py` |
| 验证器 | `{noun}_validator.py` | `architecture_validator.py` |
| 仪表板 | `{noun}_dashboard.py` | `compliance_dashboard.py` |

### 新增治理检查器流程

1. 确定类型（scanner/auditor/fixer/tool）
2. 按命名规范创建文件（用下方模板）
3. 在 `governance.py` 或 `orchestrator.py` 中注册（如需纳入 `bos-dev check`）
4. 在 `bin/bos-dev` 中添加独立命令（如需单独调用）
5. 在 `tests/` 中添加测试

### 新工具文件模板

```python
"""[工具描述].

Usage:
    python3 bin/devtools/governance/{filename}.py [--check] [--fix]

Invoked via:
    bin/bos-dev check     # (如果注册到 governance.py)
    python3 bin/devtools/governance/{filename}.py --check
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent  # SharedBrain root


def run_check(root: Path) -> list[str]:
    """执行检查，返回违规列表（空列表表示合规）。"""
    violations: list[str] = []
    # implementation
    return violations


def run_fix(root: Path) -> int:
    """自动修复问题，返回修复数量。"""
    fixed = 0
    # implementation
    return fixed


def main() -> None:
    parser = argparse.ArgumentParser(description="[description]")
    parser.add_argument("--check", action="store_true", default=True, help="运行合规检查")
    parser.add_argument("--fix", action="store_true", help="自动修复发现的问题")
    args = parser.parse_args()

    if args.fix:
        count = run_fix(ROOT)
        print(f"✅ Fixed {count} issues")
    else:
        violations = run_check(ROOT)
        if violations:
            for v in violations:
                print(f"❌ {v}")
            raise SystemExit(1)
        print("✅ All checks passed")


if __name__ == "__main__":
    main()
```

### 约束

- 每个工具必须有 `if __name__ == "__main__": main()` 入口
- 工具必须支持 `--help` 参数
- 检查工具检出违规时：**退出码 1**，正常时退出码 0
- 修复工具必须输出修复数量
- 审计结果写入 `data/audit_log.json`（结构化）或输出到 stdout
- **不得修改仓库外文件**
- 使用 `ROOT = Path(__file__).parent.parent.parent.parent` 定位仓库根目录

### 结果输出位置

| 输出类型 | 目标位置 |
|---------|---------|
| 实时检查结果 | stdout |
| 审计日志 | `bin/devtools/governance/data/audit_log.json` |
| 长期治理报告 | `analysis/analysis/logs/governance/` |
| 仪表板数据 | `dashboard/` Web 服务消费 |

### 通过 bos-dev 调用

```bash
./bin/bos-dev check     # → governance.py + architecture_review.py
./bin/bos-dev audit     # → auditors/authority_auditor.py
./bin/bos-dev validate  # → ../../rule_validator.py

# 直接调用
python3 bin/devtools/governance/governance.py
python3 bin/devtools/governance/adr_manager.py --list
python3 bin/devtools/governance/auditors/authority_auditor.py
python3 bin/devtools/governance/scanners/metadata_scanner.py --check
python3 bin/devtools/governance/fixers/metadata_fixer.py --fix
```

## 🔗 依赖关系

- **依赖于**: `bin/devtools/rule_models.py`（规则数据模型），`BOS_ROOT` 环境变量，`nucleus/`（部分扫描器）
- **被依赖于**: `bin/bos-dev`（`check`、`audit` 命令），CI/CD pipeline，git pre-commit hooks
- **对外接口**:
  - `./bin/bos-dev check` — 主治理检查
  - `./bin/bos-dev audit` — 权威链审计
  - `python3 bin/devtools/governance/*.py [--check|--fix]` — 直接调用

## ✅ 验证与测试

```bash
# 治理工具测试套件
python3 -m pytest bin/devtools/governance/tests/ -q --override-ini="addopts=" --timeout=60

# 快速冒烟测试
python3 bin/devtools/governance/governance.py --help
python3 bin/devtools/governance/adr_manager.py --help
python3 bin/devtools/governance/auditors/authority_auditor.py --help

# 完整治理检查
./bin/bos-dev check
./bin/bos-dev audit
```

## 📚 文档位置

- `docs/50-reference/52-devtools-catalog.md` — devtools 完整目录
- `bin/devtools/AGENTS.md` — devtools 层导航
- `bin/README.md` — bin/ 整体参考
- `conductor/tech-stack.md` — 治理技术决策

## 🔄 如何更新本文件

新增治理脚本时同步**路由表**和文件模板；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate bin/devtools/governance/AGENTS.md`
