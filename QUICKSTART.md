---
Type: LeafNavigator
Status: ACTIVE
Updated: '2026-05-17'
Layer: L1
Domain: repo-root
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# B-OS Quick Start Guide

## 🚀 Environment Setup

### 1. Prerequisites
- Python 3.13+
- SQLite 3.38+
- Git

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install core runtime dependencies
pip install -r requirements/core.txt
```

### 3. Verification
Run the core architecture and consistency tests:
```bash
# Verify import topology and layer isolation
python3 bin/check_import_topology.py

# Run unit tests
pytest tests/unit/nucleus
```

## 🧠 First-Success CLI Path

### 1. Offline bootstrap
```bash
bin/bos init
bin/bos doctor
```

> Offline-safe commands include `init`, `doctor`, `status`, `health`, `task list`, and
> `memory query`. The next steps require a running daemon.

### 2. Start the daemon
```bash
bin/bos daemon start
bin/bos health
```

### 3. Submit and inspect your first task
```bash
bin/bos task submit --intent "Summarise the current repository status" --yes
bin/bos task list
bin/bos task status <task_id>
bin/bos results show <task_id>
bin/bos pulse --follow
```

> This first-success path is the canonical **runtime-home** entry for the family default journey.  
> It should end in a **result-home** object (`bos results show <task_id>`), then continue with the next safe action such as `bos pulse --follow`, `bos memory query "<topic>"`, or another guided task.

### 4. Use approvals only when prompted
```bash
bin/bos approval pending --limit 10
bin/bos approval show <proposal_id>
bin/bos approval submit <proposal_id> --approver you --reason "looks good"
```

### 5. Optional richer views
```bash
bin/bos dashboard
```

## 📜 Developer Commands
- **Lint**: `make lint`
- **Format**: `make format`
- **Audit**: `make audit`
- **Full Test**: `make test`

## 🗺️ 位置与职责

本文件是仓库根级 quick start，负责给新用户一个最短 first-success 路径，并明确 result-home completion point。  
需要更完整的文档路由时，再进入 `docs/README.md` 或 `docs/01-users/README.md`；本页不承担目录级文档导航。更完整的命令解释进入 `docs/01-users/03-guides/cli-guide.md`，更细的首任务教程进入 `docs/01-users/01-getting-started/03-first-task.md`。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `QUICKSTART.md` | 根级最短上手路径 | 刚 clone 仓库时 |
| `docs/01-users/01-getting-started/02-quick-start.md` | 用户域 quickstart | 需要 docs 域路由时 |
| `docs/01-users/01-getting-started/03-first-task.md` | 首任务详细教程 | 需要更细任务旅程时 |
| `docs/01-users/03-guides/cli-guide.md` | CLI 命令真值 | 需要看完整命令行为时 |

## ✍️ 操作规范

- 保持命令可直接复制执行
- 优先写 canonical path，不混入实验性入口
- first-success 路径必须与当前 CLI 行为一致

## 🔗 依赖关系

- 依赖于：`bin/bos_cli/help_cmd.py`、`bin/bos_cli/task_cmd.py`、`bin/bos_cli/main.py`
- 被依赖于：README、用户 onboarding、首次上手说明

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate QUICKSTART.md
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- 用户入口：`docs/01-users/README.md`
- CLI 参考：`docs/01-users/03-guides/cli-guide.md`
- 首任务教程：`docs/01-users/01-getting-started/03-first-task.md`

## 🔄 如何更新本文件

- 当 first-success 命令链变化时同步更新
- 修改后重新运行 `context_compiler --validate`
