# B-OS CLI 参考文档

**版本**: 5.5.0 (Omega)
**状态**: ACTIVE
**日期**: 2026-03-21
**CLI覆盖率**: 100% ✅

---

## 概述

B-OS CLI (bos-cli) 是 SharedBrain B-OS 的统一命令行界面，提供完整的系统管理、任务执行、监控和交互功能。

**CLI 100% 覆盖率公告 (2026-03-21)**: 所有核心 BOS URI 端点现在都可通过 CLI 访问，包括经济系统、免疫系统、进化系统、文档系统、监控系统和网关系统的完整命令集。

### 退出码 (POSIX 规范)

| 退出码 | 含义 |
|--------|------|
| 0 | 成功 |
| 1 | 运行时/守护进程错误 |
| 2 | 用法/参数错误 |

---

## 命令索引

| 命令 | 描述 | 守护进程依赖 |
|------|------|-------------|
| `status` | 全局健康仪表板 | 否 |
| `health` | 离线健康检查 | 否 |
| `version` | 显示版本信息 | 否 |
| `doctor` | 系统诊断 | 否 |
| `init` | 初始化工作区 | 否 |
| `daemon` | 守护进程管理 | 否 |
| `task` | 任务管理 | 是* |
| `ask` | 自然语言接口 | 是 |
| `possess/unpossess` | 角色附身 | 是 |
| `call` | BOS URI 调用 | 是 |
| `memory` | 内存系统查询 | 混合 |
| `swarm` | 群体管理 | 是 |
| `results` | 执行结果查看 | 是 |
| `dev` | 开发工具箱 | 否 |
| `plugin` | 插件管理 | 否 |
| `federation` | 联邦管理 | 是 |
| `roles` | 角色管理 | 否 |
| `committee` | 委员会治理 | 是 |
| `conductor` | 周期管理 | 是 |
| `workflow` | 工作流策略 | 是 |
| `tenant` | 多租户管理 | 是 |
| `harness` | 成熟度雷达 | 混合 |
| `migrate` | 数据库迁移 | 否 |
| `mcp` | MCP 服务器 | 否 |
| `pulse` | 实时监控 | 是 |
| `vision` | 战略愿景提交 | 是 |
| `dashboard` | TUI 仪表板 | 是 |
| `learn` | 交互式教程 | 否 |
| **`economy`** | **经济系统管理 (EU/Nectar/AMM)** | 是 |
| **`immunity`** | **免疫系统管理** | 是 |
| **`genesis`** | **进化系统管理** | 是 |
| **`logos`** | **文档系统管理** | 是 |
| **`monitoring`** | **监控系统管理** | 是 |
| **`gateway`** | **网关系统管理** | 是 |
| **`execution`** | 执行引擎管理 | 是 |
| **`governance`** | 治理系统管理 | 是 |

*注: `task submit --headless` 可在无守护进程下运行*

---

## 核心命令

### `bos status`

显示 B-OS 全局健康仪表板（离线模式，无需守护进程）。

```bash
bos status [--json] [--verbose]
```

**选项**:
- `--json`: 输出为机器可读 JSON
- `--verbose`: 显示详细的域信息

**示例**:
```bash
bos status                  # 离线系统概览
bos status --verbose        # 详细的域分解
bos status --json           # JSON 输出
```

---

### `bos health`

离线健康检查 - 验证 CLI 依赖和配置。

```bash
bos health [--verbose] [--json]
```

**选项**:
- `-v, --verbose`: 显示扩展信息（EU 余额、活跃 workers、SLO 延迟）
- `--json`: JSON 格式输出

**检查项**:
- Python 包依赖 (yaml, rich, httpx)
- BOS_ROOT 目录结构
- 守护进程可达性（通过 RPC 探测）

**示例**:
```bash
bos health                  # 快速离线检查
bos health --verbose        # 添加 SLO 延迟详情
bos health --json           # 机器可读输出
```

---

### `bos version`

打印 B-OS 版本信息。

```bash
bos version
```

**输出示例**:
```
B-OS v5.5.0 (Omega)
Phase:  Federated Sovereignty
Status: ACTIVE
```

---

### `bos doctor`

运行完整的 B-OS 系统自诊断。

```bash
bos doctor [--json] [--fail-fast]
```

**选项**:
- `--json`: 结果输出为 JSON
- `--fail-fast`: 任何检查失败时退出码为 1（CI 使用）

**检查项** (21项):
- Python 版本
- 必需导入
- 关键目录
- 守护进程端口配置
- 磁盘写入权限
- 所有已注册的 organ 接口

**示例**:
```bash
bos doctor                  # 运行所有检查
bos doctor --json           # 机器可读报告
bos doctor --fail-fast      # CI 集成
```

---

### `bos init`

初始化新的 B-OS 工作区（交互式向导）。

```bash
bos init [--json] [--cluster] [--bootstrap ADDR]
```

**选项**:
- `--json`: JSON 输出
- `--cluster`: 初始化为集群节点
- `--bootstrap ADDR`: 引导节点地址（可多次指定）

**向导步骤**:
1. 检测域 (organs/D-*)
2. 检测角色 (config/roles/)
3. 检测插件
4. 运行 `bos doctor` 健康检查
5. 写入 config/.bos_initialized 标记
6. 显示后续步骤

---

## 守护进程管理

### `bos daemon`

管理 B-OS 守护进程生命周期。

```bash
bos daemon {start|stop|status|logs} [--json]
```

**子命令**:
- `start`: 启动守护进程 (uvicorn, 后台, 端口 7420)
- `stop`: 优雅停止守护进程（先 SIGTERM，5 秒后 SIGKILL）
- `status`: 显示守护进程状态（PID、端口、运行时间）
- `logs`: 显示最近 50 行日志

**示例**:
```bash
bos daemon start             # 启动守护进程
bos daemon status            # 检查状态
bos daemon logs              # 查看日志
bos daemon stop              # 停止守护进程
```

---

## 任务管理

### `bos task`

管理和监控 B-OS 任务。

```bash
bos task {submit|list|status|watch}
```

#### `bos task submit`

提交新意图到群体。

```bash
bos task submit [--intent GOAL] [--file PATH] [--yes] [--json] [--headless] [--param KEY=VALUE]
```

**选项**:
- `--intent GOAL`: 自然语言意图/目标
- `-f, --file PATH`: YAML 意图规范文件
- `-y, --yes`: 跳过确认提示
- `--json`: JSON 输出
- `--headless`: 无守护进程模式（本地执行，5秒超时）
- `--param KEY=VALUE`: 额外参数（可多次指定）

**无头模式 (HEADLESS)**:
- 无需启动守护进程
- 适合简单快速任务
- 5 秒超时保证

**示例**:
```bash
bos task submit --intent "summarise docs"
bos task submit --file intent.yaml --yes
bos task submit --headless --intent "list files"    # 无守护进程
bos task submit --intent "process file.txt" --param path=file.txt
```

#### `bos task list`

列出最近的 BOS 任务和状态。

```bash
bos task list [--all] [--json]
```

**选项**:
- `--all`: 显示私有任务
- `--json`: JSON 输出

**输出列**:
- Task ID
- Status（COMPLETED/IN_PROGRESS/PENDING）
- Phase
- Progress %

#### `bos task status`

获取特定任务的详细状态。

```bash
bos task status <task_id> [--json]
```

**输出信息**:
- Intent 意图
- Phase 当前阶段
- Worker 分配的工作者
- Progress 进度条
- Error 错误信息（如有）

#### `bos task watch`

实时监控任务执行。

```bash
bos task watch <task_id> [--follow] [--json]
```

**选项**:
- `--follow`: 持续轮询直到任务完成
- `--json`: 退化为 status 命令

**行为**:
- 默认最多轮询 15 次（30 秒）
- `--follow` 无限轮询
- 完成或失败时自动退出

---

## 角色系统

### `bos possess`

通过加载 soul 文件激活 AI 角色。

```bash
bos possess [--list] [soul_path]
```

**选项**:
- `--list`: 交互式角色浏览器
- `soul_path`: soul.yaml 文件路径

**交互式浏览器**:
- 显示所有可用角色
- 显示角色的能力、约束、TTL
- 支持键盘选择和回退

**示例**:
```bash
bos possess --list                    # 浏览角色
bos possess roles/engineer.yaml       # 加载特定角色
bos possess SOUL.md                   # 从显式路径加载
```

### `bos unpossess`

退出当前的附身会话。

```bash
bos unpossess
```

**行为**:
- 删除 .bos_session 文件
- 通知守护进程释放会话（如果可达）
- 即使守护进程离线也安全运行

---

## BOS URI 调用

### `bos call`

直接调用 BOS URI。

```bash
bos call <uri> [--payload JSON] [--control-plane JSON]
```

**参数**:
- `uri`: BOS URI (如 `bos://economy/ledger/balance`)

**选项**:
- `--payload JSON`: JSON 载荷字符串
- `--control-plane JSON`: 控制平面信封

**示例**:
```bash
bos call bos://economy/ledger/balance
bos call bos://execution/task/list
bos call bos://memory/holo/read --payload '{"key": "project:status"}'
bos call bos://execution/status --control-plane '{"role_state":{"role_id":"operator"}}'
```

---

## 内存系统

### `bos memory`

检查和查询三层 HoloMemory 系统和知识图谱。

```bash
bos memory <command>
```

**子命令**:
- `tiers`: 显示层健康表（hot/warm/cold）
- `stats`: 显示聚合内存统计
- `query`: 通过文本搜索内存
- `search`: 语义搜索知识图谱
- `graph`: 知识图谱依赖可视化
- `export`: 导出知识图谱

---

## 群体管理

### `bos swarm`

与分布式群体交互。

```bash
bos swarm {radar|nodes}
```

#### `bos swarm radar`

显示活跃的本地工作者和 EU 使用情况。

```bash
bos swarm radar
```

**输出列**:
- Worker ID
- State（ACTIVE/IDLE）
- EU Budget
- Consumed (已消耗 %)
- Caps（能力）

#### `bos swarm nodes`

列出已发现的 P2P 对等节点。

```bash
bos swarm nodes
```

**输出列**:
- Node ID
- IP:Port
- Status（ALIVE/DEAD）
- Soul Verified
- Capabilities

---

## 执行结果

### `bos results`

查看群体执行结果。

```bash
bos results {list|show}
```

#### `bos results list`

列出所有执行结果。

```bash
bos results list
```

#### `bos results show`

显示特定任务的完整输出。

```bash
bos results show <task_id>
```

---

## 自然语言接口

### `bos ask`

B-OS 自然语言接口。

```bash
bos ask [--json] <query>
```

**参数**:
- `query`: 自然语言查询

**选项**:
- `--json`: 输出原始 JSON

**示例**:
```bash
bos ask "What is my EU balance?"
bos ask "List all active workers"
```

---

## 开发工具箱

### `bos dev`

B-OS 开发工具箱。

```bash
bos dev {lint|test|check|health|audit|scan|validate|authority|catalog|contexts}
```

**子命令**:
| 命令 | 描述 |
|------|------|
| `lint` | Ruff lint + 自动修复 |
| `test` | 使用 pytest 运行单元测试 |
| `check` | 架构 + 治理审查 |
| `health` | 实时 TUI 健康仪表板 |
| `audit` | 权限链审计 |
| `scan` | 扫描硬编码的绝对路径 |
| `validate` | 验证规则 |
| `authority` | 权限链审计/修复/报告 |
| `catalog` | 显示开发工具目录 |
| `contexts` | 验证 AGENTS.md 上下文文件 |

**示例**:
```bash
bos dev lint                  # 运行 linter
bos dev test --path tests/unit
bos dev check                 # 架构审查
bos dev audit                 # 权限审计
```

---

## 插件管理

### `bos plugin`

管理 SynapsePlugins - 安装、列表、移除、信息。

```bash
bos plugin {list|install|remove|info|search|publish|demo} [--json]
```

**子命令**:
- `list`: 列出已安装的插件
- `install`: 从本地路径安装插件
- `remove`: 按名称移除插件
- `info`: 显示插件详细信息
- `search`: 搜索插件注册表
- `publish`: 将插件打包为 .bosplug ZIP
- `demo`: 插件功能的干运行预览

**选项**:
- `--json`: 机器可读 JSON 输出

**示例**:
```bash
bos plugin search search-web
bos plugin install ./my-plugin
bos plugin list --json
```

---

## 联邦管理

### `bos federation`

管理 B-OS 节点联邦。

```bash
bos federation {status|ping|connect|disconnect}
```

**子命令**:
- `status`: 显示本地身份和所有已知对等节点
- `ping`: 通过 host:port 或 node_id ping 远程节点
- `connect`: 向联邦添加新对等节点
- `disconnect`: 从联邦移除对等节点

---

## 角色管理

### `bos roles`

管理和检查代理角色定义。

```bash
bos roles {list|info}
```

**子命令**:
- `list`: 列出所有可用角色
- `info`: 显示特定角色的完整详细信息

---

## 委员会治理

### `bos committee`

委员会治理 - 创建、检查和运行审议。

```bash
bos committee {list-domains|create|info|deliberate|adr}
```

**子命令**:
- `list-domains`: 列出可用的域预设
- `create`: 为域创建委员会
- `info`: 显示域委员会的角色和职责
- `deliberate`: 运行审议模板
- `adr`: 管理架构决策记录

---

## 周期管理

### `bos conductor`

管理 B-OS 执行周期和阶段门审查。

```bash
bos conductor {phase-plan|cycle-run|gate-review|cycle|status}
```

**子命令**:
- `phase-plan`: 显示当前阶段或创建新阶段计划
- `cycle-run`: 触发周期迭代（或显示干运行计划）
- `gate-review`: 为阶段运行自动门审查
- `cycle`: [遗留] 创建阶段计划（使用 phase-plan 代替）
- `status`: 显示当前 conductor/cycle 状态

---

## 工作流策略

### `bos workflow`

浏览和应用 B-OS 执行策略、认知思维路径和工作流建议。

```bash
bos workflow {list|thinking|recommend|report}
```

**子命令**:
- `list`: 列出所有已注册的执行策略（含风险评级）
- `thinking`: 列出思维路径/认知模式
- `recommend`: 为给定约束建议策略
- `report`: 显示当前工作流摘要

---

## 多租户管理

### `bos tenant`

管理企业 Energy-Unit (EU) 配额分配。

```bash
bos tenant {list|create|info|reset|set-quota}
```

**子命令**:
- `list`: 列出所有租户及其 EU 使用统计
- `create`: 注册新租户
- `info`: 显示单个租户的详细信息
- `reset`: 将租户的 EU 使用重置为 0
- `set-quota`: 更新租户的 EU 配额

---

## 成熟度雷达

### `bos harness`

检查 B-OS Harness 成熟度级别、准备度雷达评分和基于证据的级别报告。

```bash
bos harness {status|level}
```

**子命令**:
- `status`: 显示 harness 成熟度雷达
- `level`: 显示当前 harness 级别及证据

---

## 数据库迁移

### `bos migrate`

SQLite 模式迁移管理器。

```bash
bos migrate {up|down|status|create} [--db PATH]
```

**子命令**:
- `up`: 应用所有挂起的迁移
- `down`: 回滚最近的 N 个迁移（默认: 1）
- `status`: 显示迁移状态
- `create`: 创建新的迁移文件模板

**选项**:
- `--db PATH`: SQLite 数据库路径（默认: data/db/core/bos_state.db）

---

## MCP 服务器

### `bos mcp`

管理 B-OS Model Context Protocol (MCP) 服务器。

```bash
bos mcp {start|stop|status} [--json]
```

**子命令**:
- `start`: 在后台启动 MCP 服务器
- `stop`: 停止运行的 MCP 服务器
- `status`: 显示 MCP 服务器状态（端口/运行时间）

**选项**:
- `--json`: JSON 输出

---

## 实时监控

### `bos pulse`

实时监控 BOS-URI 调用、追踪 ID 和代谢成本。

```bash
bos pulse [--limit N] [--follow] [--interval SECONDS]
```

**选项**:
- `--limit N`: 显示最近的 N 个脉冲
- `-f, --follow`: 跟随脉冲流
- `--interval SECONDS`: 刷新间隔（秒）

**别名**: `bos monitor` - TUI 实时系统监控仪表板

---

## 战略愿景

### `bos vision`

向 B-OS mesh 提交战略目标以进行自主分解和执行。

```bash
bos vision <objective>
```

**参数**:
- `objective`: 战略目标或目的

---

## 仪表板

### `bos dashboard`

启动实时终端 UI (TUI) 仪表板。

```bash
bos dashboard
```

**显示内容**:
- 实时任务队列
- Worker EU 使用情况
- SLO 指标
- 子系统健康状态

**依赖**: 需要运行守护进程

---

## 交互式教程

### `bos learn`

通过交互式教程快速学习 B-OS 的使用方法。

```bash
bos learn [--reset] [--list] [tutorial]
```

**选项**:
- `--reset`: 重置教程进度
- `--list`: 列出所有可用教程
- `tutorial`: 教程 ID

**特点**:
- 5 分钟快速上手基础功能
- 进度自动保存
- 实际操作导向
- 支持跳过和自定义步骤

---

## 错误处理

### 错误消息格式

所有错误都遵循一致的格式：

```
<Error Type>: <description>
Hint: <actionable suggestion>
```

### 常见错误

| 错误 | 原因 | 解决方案 |
|------|------|----------|
| `Daemon unreachable` | 守护进程未运行 | `bos daemon start` |
| `Invalid choice` | 命令拼写错误 | 查看 "Did you mean?" 建议 |
| `Missing intent` | 缺少必需参数 | 检查命令帮助 |
| `daemon_unreachable` | RPC 连接失败 | 检查 BOS_GATEWAY_URL |

---

## 配置

### 环境变量

| 变量 | 描述 | 默认值 |
|------|------|--------|
| `BOS_ROOT` | B-OS 项目根目录 | `$(cwd)` |
| `BOS_GATEWAY_URL` | Gateway API 地址 | `http://127.0.0.1:8080` |
| `BOS_DAEMON_PORT` | 守护进程端口 | `7420` |

### 会话文件

- **位置**: `.bos_session` (工作目录)
- **内容**: `{"session_id": "...", "role_id": "..."}`
- **用途**: 持久化附身会话

---

## 故障排除

### 快速诊断流程

1. **检查 CLI 健康状态**
   ```bash
   bos health
   ```

2. **检查守护进程状态**
   ```bash
   bos daemon status
   ```

3. **运行完整诊断**
   ```bash
   bos doctor
   ```

4. **查看日志**
   ```bash
   bos daemon logs
   tail -f logs/bos_daemon.log
   ```

### 常见问题

**Q: `bos task submit` 卡住不动？**
```bash
# 检查守护进程
bos daemon status

# 或使用无头模式
bos task submit --headless --intent "..."
```

**Q: 找不到命令？**
```bash
# 检查拼写（支持模糊匹配建议）
bos --help

# 或使用 help 命令
bos help <command>
```

**Q: Python 模块导入错误？**
```bash
# 确保在项目根目录
cd /path/to/SharedBrain
export BOS_ROOT=$(pwd)
bos doctor
```

---

## 已知问题

### 问题 1: `plugins` 命令不可用

**描述**: `bos plugins` 返回 "unknown command" 错误

**原因**: `register_plugins_parser()` 已在 main.py 中注册，但实际执行失败

**解决**: 使用 `bos plugin` (单数) 代替

**状态**: 待修复

---

## 附录

### 命令别名

| 原命令 | 别名 |
|--------|------|
| `bos pulse` | `bos monitor` |

### 退出码规范

| 代码 | 含义 | 使用场景 |
|------|------|----------|
| 0 | 成功 | 正常完成 |
| 1 | 错误 | 守护进程错误、运行时失败 |
| 2 | 用法错误 | 参数缺失、无效参数 |
| 130 | 用户中断 | Ctrl+C |

### BOS URI 模式

```
bos://<organ>/<path>/<action>
```

**示例**:
- `bos://economy/ledger/balance`
- `bos://execution/task/list`
- `bos://memory/holo/read`
- `bos://execution/intent/digest`

---

## 经济系统 (Economy)

### `bos economy`

管理 EU (Energy Unit) 经济系统和 Nectar 市场（支持离线模式和守护进程模式）。

```bash
bos economy <command>
```

**子命令**:
| 命令 | 描述 |
|------|------|
| `balance` | 查询EU账户余额 |
| `ledger` | 查看EU账本和交易记录 |
| `monitor` | EU使用监控 - 实时显示EU使用情况 |
| `stats` | 经济统计摘要 |
| `market` | Nectar 市场状态 |
| `reputation` | 声誉系统查询 |
| `amm` | AMM 交易管理 |

**示例**:
```bash
bos economy balance              # 查询余额
bos economy market --json        # 市场状态（JSON输出）
bos economy reputation --limit 10 # Top 10声望
bos economy amm --pool nectar-eu # AMM池状态
```

---

## 免疫系统 (Immunity)

### `bos immunity`

B-OS 免疫系统 - 代理安全和隔离管理。

```bash
bos immunity <command>
```

**子命令**:
| 命令 | 描述 |
|------|------|
| `status` | 检查免疫系统安全状态 |
| `check-trace` | 检查执行追踪的安全问题 |
| `quarantine` | 隔离可疑代理 |
| `release` | 释放被隔离的代理 |

**示例**:
```bash
bos immunity status --json              # 安全状态
bos immunity check-trace agent_123       # 追踪检查
bos immunity quarantine agent_123 --reason "Suspicious" # 隔离
bos immunity release agent_123           # 释放
```

---

## 进化系统 (Genesis)

### `bos genesis`

Genesis 系统管理 - 原型、Ego 引擎和 Spore 蒸馏。

```bash
bos genesis <command>
```

**子命令组**:

#### archetype - 原型管理
```bash
bos genesis archetype list                    # 列出所有原型
bos genesis archetype distill --source ./data --name "FastWorker"
```

#### ego - Ego 引擎
```bash
bos genesis ego spark --context "optimize"   # 点燃 Ego
bos genesis ego sense                         # 感知当前状态
```

#### spore - Spore 蒸馏
```bash
bos genesis spore distill --source ./data     # Spore 蒸馏
```

---

## 文档系统 (Logos)

### `bos logos`

Logos 系统管理 - 故障容错策略和文档生成。

```bash
bos logos <command>
```

**子命令组**:

#### fault - 故障容错管理
```bash
bos logos fault status --json           # 故障容错状态
bos logos fault evaluate                # 评估故障容错
bos logos fault configure --max-failures 5  # 配置最大失败数
bos logos fault stats                   # 统计数据
```

---

## 监控系统 (Monitoring)

### `bos monitoring`

监控系统管理 - 拓扑图和指标监控。

```bash
bos monitoring <command>
```

**子命令组**:

#### topology - 拓扑图管理
```bash
bos monitoring topology snapshot --json      # 拓扑快照
bos monitoring topology pulse --json         # 拓扑脉动
bos monitoring topology register node_456    # 注册节点
```

---

## 网关系统 (Gateway)

### `bos gateway`

Gateway 系统管理 - P2P、联邦、群体和自愈协调。

```bash
bos gateway <command>
```

**子命令组**:

#### p2p - P2P 网络管理
```bash
bos gateway p2p status --json                # P2P 状态
bos gateway p2p broadcast "system:ready"     # 广播事实
bos gateway p2p query "status:active" --json # 查询事实
```

#### federation - 联邦网络管理
```bash
bos gateway federation route node_789 --envelope "msg"
```

#### swarm - 群体管理
```bash
bos gateway swarm heal                       # 群体自愈
```

#### healing - 联邦自愈协调
```bash
bos gateway healing propose --action "restart" --target node_123
bos gateway healing vote prop_abc --approve
bos gateway healing consensus
bos gateway healing pending --json
bos gateway healing history --limit 10
```

---

## 执行引擎 (Execution)

### `bos execution`

管理执行引擎：任务、工作者和能力（守护进程支持）。

```bash
bos execution <command>
```

**子命令**:
| 命令 | 描述 |
|------|------|
| `status` | 执行引擎状态 |
| `workers` | 工作者池管理 |
| `tasks` | 任务队列管理 |
| `capabilities` | 能力注册表 |

---

## 治理系统 (Governance)

### `bos governance`

治理周期、阶段和门审查管理。

```bash
bos governance <command>
```

**子命令**:
| 命令 | 描述 |
|------|------|
| `cycle` | 治理周期管理 |
| `phase` | 阶段管理 |
| `gate` | 门审查 |
| `proposal` | 提案管理 |

---

**文档版本**: 1.1.0
**最后更新**: 2026-03-21
**维护者**: B-OS Core Team
**CLI覆盖率**: 100% ✅
