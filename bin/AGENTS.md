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

# 🚀 bin — 统一 B-OS 命令行入口

## ⚡ 快查

- 全功能入口 → `./bin/bos`
- 开发工具 → `bos dev`（取代旧版 `bos-dev`）
- 实时观测流 → `bos pulse --follow`（主要 live stream；`bos monitor` 为兼容别名）
- 系统状态 → `bos status`
- 守护进程 → `bos daemon`

## 🗺️ 位置与职责

> `bin/` 提供了 SharedBrain B-OS 的**单体化 CLI 入口**。通过 `./bin/bos`，用户可以管理系统生命周期、执行开发任务、监控全域脉冲以及与分布式蜂群交互。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `bos` | **唯一入口**：自动处理自举、路径设置与命令分发 | 执行任何操作时的首选入口 |
| `bos dev` | 统一开发者入口：`lint` `test` `check` `audit` `validate` 等 | 执行开发、测试或治理任务时 |
| `bos pulse --follow` | 主要实时观测流：展示 Trace 流、EU 余额与内稳态动机 | 观察系统实时运行状态时（主推） |
| `bos monitor` | 兼容别名（compatibility alias for `bos pulse --follow`）| 维护旧版脚本或习惯时 |
| `bos_cli/` | CLI 核心实现：包含 `dev_cmd.py`, `pulse.py`, `status.py` 等模块 | 扩展 CLI 命令或修改交互逻辑时 |
| `bos-dev` | (DEPRECATED) 旧版开发入口，已重定向至 `bos dev` | 维护遗留脚本时 |
| `bos_daemon.py` | (DEPRECATED) 旧版启动脚本，已重定向至 `bos daemon` | — |
| `devtools/` | 底层治理工具实现 | 添加新原子工具时 → 见 `devtools/AGENTS.md` |
| `ops/` | 运维与部署脚本 | 生产环境管理与监控 |

## ✍️ 操作规范

### 命名规范

- 顶层入口：保持 `bos`
- Python 模块：`snake_case.py` (位于 `bos_cli/`)
- 命令分发：使用 `argparse` subparsers 注册

### 约束

- **单一入口原则**：所有新功能必须作为 `bos` 的子命令实现。
- **自举透明性**：`bin/bos` 必须自动处理 `PYTHONPATH`，无需用户手动配置。
- **BOS-URI 优先**：CLI 命令应尽可能通过 `bos_call` 与系统交互，实现联邦透明。

### 关键命令

```bash
./bin/bos dev lint       # 质量审计
./bin/bos dev test       # 运行 Pytest
./bin/bos pulse --follow  # 主要实时观测流（推荐）
./bin/bos monitor        # 兼容别名，等效 bos pulse --follow
./bin/bos daemon start   # 启动 B-OS 守护进程
./bin/bos status         # 离线健康检查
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
  - `python3 -m bin.ops.bos_monitor` — 运维监控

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
