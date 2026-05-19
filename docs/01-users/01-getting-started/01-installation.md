---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-17'
Authority: docs/AGENTS.md
Layer: L1
Domain: docs/01-users/01-getting-started
Summary: Complete installation guide for SharedBrain B-OS, covering prerequisites, virtual environment setup, dependencies, and verification.
Tags:
  - installation
  - setup
  - prerequisites
  - getting-started
---

## 0. 形式化摘要 ≝

```logic
Document(InstallationGuide) :
    Define(Goal)    : 帮助用户在干净环境中完成 B-OS 安装
    Define(Scope)   : 系统要求、环境准备、依赖安装、验证步骤
□ (Installation_Success ↔ All_prerequisites_met ∧ Dependencies_installed ∧ Health_check_passed)
Constraint: "[!!] Commands must be tested on fresh OS installations"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户询问"如何安装"或"安装失败"时优先使用本页。
>
> **使用时机**:
> 1. 新用户首次安装
> 2. 排查安装问题
> 3. CI/CD 环境配置
>
> **禁止行为**:
> - 不要跳过虚拟环境步骤
> - 不要假设用户已安装 Python 3.13+

---

# Installation Guide

> **Time Required**: 10-15 minutes  
> **Difficulty**: Beginner

## System Requirements

### Supported Operating Systems

| OS | Version | Status | Notes |
|----|---------|--------|-------|
| macOS | 12+ (Monterey) | ✅ Fully Supported | Both Intel and Apple Silicon |
| Ubuntu | 22.04 LTS | ✅ Fully Supported | Primary development platform |
| Debian | 11+ | ✅ Supported | - |
| CentOS/RHEL | 8+ | 🟡 Supported | May require additional packages |
| Windows | 10/11 | 🟡 Supported | Use WSL2 recommended |

### Hardware Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4 GB | 8+ GB |
| Disk | 10 GB free | 50+ GB free |
| Network | Internet connection | Stable broadband |

### Required Software

- **Python**: 3.13 or higher
- **Git**: 2.30 or higher
- **pip**: 24.0 or higher

---

## Step 1: Install Prerequisites

### macOS

```bash
# Install Homebrew if not present
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.13+
brew install python@3.13 git

# Verify installation
python3 --version  # Should show 3.13.x
git --version
```

### Ubuntu/Debian

```bash
# Update package list
sudo apt-get update

# Install Python 3.13 and dependencies
sudo apt-get install -y python3.13 python3.13-venv python3.13-dev python3-pip git

# Verify installation
python3.13 --version
git --version
```

### CentOS/RHEL

```bash
# Enable EPEL repository
sudo dnf install -y epel-release

# Install Python 3.13 (may require additional repos)
sudo dnf install -y python3.13 python3.13-pip git

# Verify installation
python3.13 --version
git --version
```

### Windows (WSL2)

1. Install WSL2 following [Microsoft's guide](https://docs.microsoft.com/en-us/windows/wsl/install)
2. Open WSL2 terminal and follow Ubuntu instructions above

---

## Step 2: Clone the Repository

```bash
# Clone the repository
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain

# Or if you already have it
cd /path/to/SharedBrain
```

---

## Step 3: Set Up Virtual Environment

```bash
# Create virtual environment
python3.13 -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate

# Verify activation (should show .venv path)
which python
```

> 💡 **Tip**: The virtual environment keeps B-OS dependencies isolated from your system Python.

---

## Step 4: Install Dependencies

### Core Dependencies

```bash
# Install runtime-core requirements
pip install -r requirements/core.txt

# Or install in development mode
pip install -e .
```

### Verify Installation

```bash
# Check installed packages
pip list | grep -E "(bos|sharedbrain)"

# Verify the repo-local CLI entrypoint
bin/bos --help
# Should print the top-level command catalog
```

---

## Step 5: Environment Configuration

### Create Environment File

```bash
# Copy example environment file
cp .env.example .env

# Edit with your preferred editor
nano .env  # or vim, code, etc.
```

### Essential Configuration

Edit `.env` with at least these settings:

```bash
# Core Settings
BOS_ENV=development
BOS_HOME=/path/to/SharedBrain/data

# API Keys (optional for basic usage)
# OPENAI_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here

# Daemon Settings
BOS_API_PORT=7420
BOS_HEALTH_PORT=8080
BOS_MCP_SSE_PORT=7421

# Database (SQLite default)
DATABASE_URL=sqlite:///data/sharedbrain.db
```

### Create Data Directory

```bash
mkdir -p data/db
touch data/.gitkeep
```

---

## Step 6: Verify Installation

### Health Check + offline bootstrap

```bash
# Prepare the workspace and run offline-safe checks
bin/bos init
bin/bos doctor
bin/bos health
```

Expected output:
```
✓ CLI available
✓ Configuration valid
✓ Data directories exist
✓ Dependencies satisfied
⚠ Daemon not running (expected for fresh install)
```

> ✅ **Default operator path**: stay on the runtime core path (`bin/bos` CLI + daemon) for first success.
> Frontend/demo surfaces are useful later, but they are lower-maturity surfaces than the core operator journey.

### Test Basic Commands

```bash
# Check CLI version
bin/bos --version

# View help
bin/bos --help

# Check system status (offline)
bin/bos status
```

---

## Step 7: Start the Daemon (Optional)

For full functionality, start the B-OS daemon:

```bash
# Start daemon in foreground (for testing)
bin/bos daemon start

# Or start in background
bin/bos daemon start --detach

# Verify daemon is running
bin/bos health
```

---

## Troubleshooting

### Python Version Issues

**Problem**: `python3.13: command not found`

**Solution**:
```bash
# Check available Python versions
ls -la /usr/bin/python*

# If 3.13 is installed with different name, use:
python3 -m venv .venv
```

### Permission Errors

**Problem**: `Permission denied` during pip install

**Solution**:
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# If still failing, check ownership
sudo chown -R $USER:$USER /path/to/SharedBrain
```

### Missing Dependencies

**Problem**: `No module named 'xyz'`

**Solution**:
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall

# Or install specific package
pip install package-name
```

### Port Already in Use

**Problem**: `Address already in use` when starting daemon

**Solution**:
```bash
# Find process using port 7420
lsof -i :7420

# Kill existing process
kill -9 <PID>

# Or change port in .env
BOS_API_PORT=7421
```

### Virtual Environment Not Activating

**Problem**: `source .venv/bin/activate` has no effect

**Solution**:
```bash
# Check if venv exists
ls -la .venv/bin/activate

# Recreate if corrupted
rm -rf .venv
python3.13 -m venv .venv
source .venv/bin/activate
```

---

## Next Steps

✅ **Installation Complete!** Now you can:

1. **[Quick Start Guide](02-quick-start.md)** - Run your first task in 5 minutes
2. **[CLI Guide](../03-guides/cli-guide.md)** - Learn all available commands
3. **[User Manual](../02-user-manual/user-manual.md)** - Deep dive into B-OS features

---

## Uninstallation

If you need to remove B-OS:

```bash
# Stop daemon if running
bos daemon stop

# Deactivate virtual environment
deactivate

# Remove directory
cd ..
rm -rf SharedBrain

# Optional: Remove data directory
rm -rf ~/.sharedbrain
```

---

## Getting Help

- 📖 [Documentation](../README.md)
- 💬 [GitHub Discussions](https://github.com/starlink-awaken/SharedBrain/discussions)
- 🐛 [Issue Tracker](https://github.com/starlink-awaken/SharedBrain/issues)
- 🤖 Run `bos help` for CLI assistance

## 🗺️ 位置与职责

本页是 `docs/01-users/01-getting-started/` 的安装叶子节点，负责把新用户带到可验证的本地安装完成状态。  
它覆盖 prerequisites、virtualenv、core dependency install 和 first health checks，但不替代 quickstart / first-task 的 first-success journey。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/01-users/01-getting-started/01-installation.md` | 安装与环境准备 | 首次 clone 仓库或重建干净环境时 |
| `docs/01-users/01-getting-started/02-quick-start.md` | 最短 first-success 路径 | 安装完成后，需要快速跑通 CLI + daemon 时 |
| `docs/01-users/01-getting-started/03-first-task.md` | 首任务详细教程 | 已完成安装，准备执行第一个真实任务时 |
| `docs/01-users/03-guides/cli-guide.md` | CLI 命令真值 | 需要查看详细命令边界与参数时 |

## ✍️ 操作规范

- 安装路径默认先走 runtime core path（`bin/bos` CLI + daemon），不要把 frontend / demo / ecosystem growth surfaces 写成首个成功路径。
- 保留 offline bootstrap 与 daemon-backed 边界说明，先完成 `init` / `doctor` / `health`，再进入 daemon workflows。
- 依赖安装说明统一对齐 `requirements/core.txt` 与 repo-local `bin/bos` entrypoint。

## 🔗 依赖关系

- 依赖于：`requirements/core.txt`、`bin/bos`、`QUICKSTART.md`、`docs/01-users/03-guides/cli-guide.md`
- 被依赖于：`docs/01-users/README.md`、`02-quick-start.md`、`03-first-task.md`、新用户 onboarding 路径

## ✅ 验证与测试

```bash
python3 -m organs.D_Logos.organs.context_compiler --validate docs/01-users/01-getting-started/01-installation.md
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" --tb=no
python3 -m pytest tests/unit/test_backlog_doc_truth_refresh.py -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- root onboarding：`../../../QUICKSTART.md`
- docs quickstart：`02-quick-start.md`
- 首任务教程：`03-first-task.md`
- CLI Guide：`../03-guides/cli-guide.md`

## 🔄 如何更新本文件

- 当安装依赖、bootstrap 命令或 repo-local CLI entrypoint 变化时，同步更新步骤与验证块。
- 保留 runtime core default path 与 lower-maturity surfaces 的边界提示，不把增长面写成默认 onboarding。
- 修改后重新运行本页验证命令。
