---
Type: ModuleNavigator
Layer: L2
Domain: bin
Module: devtools
Status: ACTIVE
Updated: 2026-03-07
Authority: 4
Compiled-From: []
Keywords: [devtools, tools, catalog, governance, quality, architecture, testing, registration]
---

# 🛠️ bin/devtools — 开发与治理工具集

## ⚡ 快查

- 注册新工具到目录 → `52-devtools-catalog.md` + `bos-dev` 子命令
- 质量检查工具 → `quality/`
- 架构分析工具 → `architecture/`
- 测试辅助工具 → `testing/`
- 治理/合规工具 → `governance/`

## 🗺️ 位置与职责

> `bin/devtools/` 是所有**开发工具、治理检查器、测试辅助工具和代码质量扫描器**的集合。这里的每个工具都是独立可执行的 Python 脚本，通过 `bin/bos-dev` 统一分发，或直接通过 `python3 bin/devtools/<tool>.py` 调用。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `governance/` | 架构合规性、ADR 管理、技术债追踪、审计 → 见 `governance/AGENTS.md` | 治理检查、合规验证、ADR 操作时 |
| `validation/` | 文件结构验证脚本 | 验证目录/文件结构合规性时 |
| `hooks/` | Git pre-commit hooks（YAML metadata、硬编码路径、代码质量） | 修改提交检查逻辑时 |
| `cleanup/` | 运维清理工具 | 清理过期文件或状态时 |
| `docs_alignment/` | 文档与代码对齐扫描器 | 检查文档是否与代码同步时 |
| `architecture_cleanup/` | 分阶段架构清理编排器 | 执行架构迁移计划时 |
| `cron/` | 定时维护任务 | 查看或修改计划任务时 |
| `health_dashboard.py` | 实时 TUI 健康监控（`bos-dev health`） | 查看系统运行状态时 |
| `smart_test_runner.py` | NKS 驱动的智能测试选择器 | 智能运行受影响测试时 |
| `benchmark_nks.py` | NKS 知识图谱性能基准 | 评估 NKS 图谱性能时 |
| `nks_dashboard.py` | NKS 知识图谱 TUI | 可视化 NKS 状态时 |
| `workspace_mapper.py` | 多项目工作空间认知地图 | 分析工作空间结构时 |
| `arena_engine.py` | Agent 性能评估引擎 | 评估 agent 表现时 |
| `scan_hardcoded_paths.py` | 硬编码路径 AST 扫描器（`bos-dev scan`） | 检查硬编码路径违规时 |
| `rule_models.py` | 规则数据模型库（被其他工具导入） | 修改规则数据结构时 |
| `rule_validator.py` | L2-Law 规则合规验证（`bos-dev validate`） | 验证规则合规性时 |
| `compile_rules.py` | 规则矩阵编译器 | 重新编译 L2-Law 规则时 |
| `architecture_review.py` | 架构质量扫描器（`bos-dev check`） | 检查架构合规时 |
| `impact_tracker.py` | 变更影响分析 | 评估代码变更波及范围时 |
| `sync_ssot.py` | SSOT 完整性同步 | 同步单一数据源时 |
| `mcp_avatar_swarm_tools.py` | Swarm 发现与编排工具 | 管理 avatar swarm 时 |
| `register_cognitive_nodes.py` | 认知节点注册 | 注册新认知节点时 |
| `doc_state_updater.py` | 文档状态管理 | 批量更新文档状态字段时 |
| `architecture_consolidation.py` | 架构整合工具 | 合并/整理架构层时 |
| `architecture_cleanup.py` | 架构清理（顶层入口） | 触发架构清理流程时 |

## ✍️ 操作规范

### 命名规范

- 所有工具脚本：`{verb}_{noun}.py`（如 `scan_hardcoded_paths.py`、`compile_rules.py`）
- 管理器类脚本：`{noun}_manager.py`（如在 governance/ 中）
- 仪表板类脚本：`{noun}_dashboard.py`（如 `health_dashboard.py`）
- 子目录：全小写 `snake_case`（如 `governance/`、`validation/`）

### 约束

- 每个工具必须是**独立可执行**的（有 `if __name__ == "__main__": main()` 入口）
- 工具必须支持 `--help` 参数
- 新工具添加后必须在 `bin/bos-dev` 中注册分发条目
- 新工具必须更新 `docs/50-reference/52-devtools-catalog.md`
- 工具输出到 stdout（结果）或 stderr（错误/日志），不得静默失败
- `rule_models.py` 是纯库模块，不得作为脚本执行

### 新增工具流程

1. 在 `bin/devtools/` 创建 `{verb}_{noun}.py`，遵循下方模板
2. 在 `bin/bos-dev` 的分发表中添加条目
3. 在 `docs/50-reference/52-devtools-catalog.md` 注册
4. 添加对应测试（如适用）

```python
"""[工具描述].

Usage:
    python3 bin/devtools/{filename}.py [--check] [--fix]
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent  # SharedBrain root


def main() -> None:
    parser = argparse.ArgumentParser(description="[description]")
    parser.add_argument("--fix", action="store_true", help="自动修复问题")
    args = parser.parse_args()
    # implementation


if __name__ == "__main__":
    main()
```

## 🔗 依赖关系

- **依赖于**: `nucleus/`（部分工具），`bos_daemon/main.py`（metrics），`BOS_ROOT` 环境变量
- **被依赖于**: `bin/bos-dev`（主分发器），CI/CD pipeline，git pre-commit hooks
- **对外接口**:
  - `bin/bos-dev <command>` — 统一调用入口
  - `python3 bin/devtools/<tool>.py [args]` — 直接调用

## ✅ 验证与测试

```bash
# devtools 单元测试
python3 -m pytest tests/unit/bin/devtools/ -q --override-ini="addopts=" --timeout=60

# governance 工具测试
python3 -m pytest bin/devtools/governance/tests/ -q --override-ini="addopts=" --timeout=60

# 快速冒烟测试
python3 bin/devtools/scan_hardcoded_paths.py --help
python3 bin/devtools/rule_validator.py --help
python3 bin/devtools/architecture_review.py --help
```

## 📚 文档位置

- `docs/50-reference/52-devtools-catalog.md` — 完整工具目录
- `bin/README.md` — bin/ 整体参考
- `bin/devtools/governance/AGENTS.md` — 治理工具详细导航

## 🔄 如何更新本文件

新增工具后在 `52-devtools-catalog.md` 和本文件**路由表**各补一行；更新 `Updated:` 字段。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate bin/devtools/AGENTS.md`
