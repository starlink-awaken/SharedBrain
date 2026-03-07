---
Type: DomainNavigator
Layer: L1
Domain: bin
Status: ACTIVE
Updated: 2026-03-07
Authority: 4
Compiled-From: []
Keywords: [bin, CLI, bos, bos-dev, devtools, entry-point, scripts, tools]
---

# 🚀 bin — 可执行入口点与开发者工具层

## ⚡ 快查

- 运行系统 → `./bos` 或 `./bos_cli`
- 开发工具/质量检查 → `bos-dev`（或 `python3 bin/bos-dev`）
- 新增 CLI 命令 → `bos_cli/commands/` 或 `bos_cli/`
- 新增开发工具 → `bin/devtools/`（见 devtools/AGENTS.md）
- 运维脚本 → `ops/`

## 🗺️ 位置与职责

> `bin/` 是 B-OS 所有**可执行脚本、CLI 客户端、开发工具和运维脚本**的统一入口层。它不包含业务逻辑，仅负责分发调用：入口点委托给 `bos_daemon/`（包），工具委托给 `devtools/`，运维脚本在 `ops/`。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `bos-dev` | 统一开发者入口（Python 脚本）；`lint` `test` `check` `health` `audit` `scan` `validate` 等所有日常开发任务 | 执行任何开发或治理任务时的第一入口 |
| `bos` | BOS CLI 启动器（bash wrapper → `bos_cli`） | 与运行中的守护进程交互时 |
| `bos_cli/` | CLI 客户端实现：`api_client.py`（HTTP 客户端）、`main.py`（命令实现）、`ui.py`（TUI 工具） | 修改 CLI 命令、HTTP 客户端行为或 TUI 时 |
| `bos_daemon/` | **薄 SHIM 层**，仅委托给根目录 `bos_daemon/` 包 | 查看 shim 结构时；**勿在此添加逻辑** |
| `bos_daemon/main.py` | Shim：`from bos_daemon.api import app` | — |
| `bos_daemon/swarm_standby.py` | Shim：`from bos_daemon.swarm import start_swarm_standby_workers` | — |
| `devtools/` | 开发与治理工具集合（架构检查、测试、基准、NKS、工作空间映射等） | 添加新开发/治理工具时 → 见 `devtools/AGENTS.md` |
| `examples/` | 使用示例和参考 demo | 查阅 API 用法示例时 |
| `ops/` | 运维脚本：部署、监控、worker 启动、swarm 扩缩容 | 部署、扩缩容、监控运行系统时 |

## ✍️ 操作规范

### 命名规范

- 可执行脚本：`kebab-case`（如 `bos-dev`、`bos`）
- Python 模块目录：`snake_case`（如 `bos_cli/`、`bos_daemon/`）
- devtools 脚本：`snake_case.py`（如 `health_dashboard.py`）
- ops 脚本：`snake_case.py` 或 `.sh`

### 约束

- **bin/bos_daemon/ 只放 shim**：绝不在 `bin/bos_daemon/` 中添加业务逻辑
- **bos_cli/ 只放 CLI 逻辑**：API 逻辑属于 `bos_daemon/api.py`
- 所有脚本通过 `BOS_ROOT` 环境变量（由 `bos-dev` 自动设置）定位仓库根目录
- 新工具必须注册到 `bos-dev` 分发表 **并** 更新 `docs/50-reference/52-devtools-catalog.md`

### 关键 bos-dev 命令

```bash
./bin/bos-dev lint       # ruff check + auto-fix
./bin/bos-dev test       # pytest tests/unit/
./bin/bos-dev check      # governance + architecture review
./bin/bos-dev health     # live TUI health dashboard
./bin/bos-dev audit      # authority-chain audit
./bin/bos-dev scan       # 扫描硬编码路径
./bin/bos-dev validate   # 验证 L2-Law 规则
./bin/bos-dev catalog    # 打开 devtools 目录
./bin/bos-dev --help     # 完整用法
```

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `BOS_API_PORT` | `7420` | 守护进程 API 端口 |
| `BOS_DAEMON_URL` | `http://127.0.0.1:7420` | 完整 URL 覆盖 |
| `BOS_ROOT` | 自动设置 | 仓库根目录路径 |
| `BOS_DEBUG` | — | 启用 bos_cli 详细调试输出 |

## 🔗 依赖关系

- **依赖于**: `bos_daemon/`（根包），`nucleus/`（间接），`organs/`（间接）
- **被依赖于**: 开发者工作流，CI/CD pipeline，运维团队
- **对外接口**:
  - `./bin/bos <command>` — CLI 客户端
  - `./bin/bos-dev <command>` — 开发工具统一入口
  - `python3 bin/ops/bos_monitor.py` — 运维监控

## ✅ 验证与测试

```bash
# bos_cli 单元测试
python3 -m pytest tests/unit/bin/ -q --override-ini="addopts=" --timeout=60

# bos-dev 自检
./bin/bos-dev --help

# shim 导入验证
python3 -c "import bin.bos_daemon.main" 2>/dev/null || python3 bin/bos_daemon/main.py --help
```

## 📚 文档位置

- `bin/README.md` — 完整 bin/ 参考手册
- `docs/50-reference/52-devtools-catalog.md` — devtools 完整目录
- `bos_daemon/AGENTS.md` — 守护进程包导航
- `bin/devtools/AGENTS.md` — devtools 层导航

## 🔄 如何更新本文件

新增工具/命令时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate bin/AGENTS.md`
