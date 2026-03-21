# B-OS CLI 命令结构分析报告

**生成日期**: 2026-03-21
**分析范围**: bin/bos_cli/ 目录 + main.py 注册机制
**分析者**: worker-4

---

## 1. 目录结构概览

```
bin/bos_cli/
├── __init__.py              # 包入口，导出 main
├── main.py                  # CLI 主入口，命令注册中心
├── bootstrap.py             # 项目根目录路径确保
├── api_client.py            # Daemon HTTP/RPC 客户端
├── ui.py                    # Rich UI 组件 (console, table, helpers)
│
├── 核心命令模块 (29个命令文件)
├── ask.py                   # 自然语言接口
├── committee.py             # 委员会治理
├── conductor_cmd.py         # 周期管理
├── daemon_cmd.py            # 守护进程生命周期
├── dev_cmd.py               # 开发工具箱
├── doctor.py                # 系统诊断
├── federation.py            # 联邦管理
├──ハarness.py               # 成熟度雷达
├── help_cmd.py              # 帮助系统
├── init_cmd.py              # 初始化向导
├── mcp_cmd.py               # MCP 服务器管理
├── memory.py                # 内存系统 + 知识图谱
├── migrate.py               # 数据库迁移
├── plugin.py                # 插件管理（单数）
├── plugins.py               # 插件发现性扩展（复数）
├── pulse.py                 # 实时监控
├── roles.py                 # 角色管理
├── task_cmd.py              # 任务管理（含 HEADLESS 模式）
├── tenant.py                # 多租户管理
├── tutorial.py              # 交互式教程
├── version.py               # 版本信息（内嵌在 main.py）
├── vision.py                # 战略愿景提交
├── workflow_cmd.py          # 工作流策略
│
├── 内嵌命令 (在 main.py 中实现)
├── status                   # 全局健康仪表板 (通过 status.py)
├── health                   # 内嵌在 main.py
├── possess/unpossess        # 角色附身系统
├── call                     # BOS URI 调用
├── swarm                    # 群体管理
├── results                  # 执行结果查看
├── dashboard                # TUI 仪表板
│
└── 未注册/模块级命令 (未在 main.py 中注册)
    ├── economy.py            # 经济系统 CLI (未注册)
    ├── execution.py          # 执行引擎 CLI (未注册)
    ├── governance.py         # 治理系统 CLI (未注册)
    ├── cluster_monitor.py    # 集群监控 (未注册)
    └── avatar.py             # 头像/角色 CLI (未注册)
```

---

## 2. main.py 命令注册机制

### 2.1 注册流程

```python
# main.py 中的注册顺序 (行 1186-1498)

1. status          → 直接注册 (行 1187)
2. health          → 直接注册 (行 1218)
3. possess         → 直接注册 (行 1252)
4. unpossess       → 直接注册 (行 1280)
5. call            → 直接注册 (行 1298)
6. swarm           → 直接注册 (行 1325)
7. task            → register_task_parser() (行 1348)
8. dev             → register_dev_parser() (行 1352)
9. memory          → register_memory_parser() (行 1355)
10. dashboard       → 直接注册 (行 1358)
11. results         → 直接注册 (行 1376)
12. mcp             → register_mcp_parser() (行 1400)
13. migrate         → register_migrate_parser() (行 1404)
14. ask             → register_ask_parser() (行 1407)
15. federation      → register_federation_parser() (行 1410)
16. plugin          → register_plugin_parser() (行 1413)
17. plugins         → register_plugins_parser() (行 1416) ⚠️
18. roles           → register_roles_parser() (行 1419)
19. committee       → register_committee_parser() (行 1422)
20. conductor       → register_conductor_parser() (行 1425)
21. learn           → register_tutorial_parser() (行 1428)
22. workflow        → register_workflow_parser() (行 1431)
23. tenant          → register_tenant_parser() (行 1434)
24. version         → 直接注册 (行 1437)
25. doctor          → register_doctor_parser() (行 1446)
26. harness         → register_harness_parser() (行 1449)
27. init            → 直接注册 (行 1452)
28. daemon          → register_daemon_parser() (行 1494)
29. pulse           → register_pulse_parser() (行 1497)
30. vision          → register_vision_parser() (行 1500)
31. help            → register_help_parser() (行 1504)
32. monitor         → pulse 别名 (行 1543)
```

### 2.2 注册方式类型

| 类型 | 命令数 | 示例 |
|------|--------|------|
| 直接注册 (add_parser) | 9 | status, health, possess, call, swarm, dashboard, results, version, init |
| 函数注册 (register_*_parser) | 22 | task, dev, memory, mcp, migrate, ask, federation, plugin, roles, committee, conductor, learn, workflow, tenant, doctor, harness, daemon, pulse, vision, help, plugins |
| 别名 | 1 | monitor → pulse |

---

## 3. 已注册命令清单

### 3.1 核心系统命令 (9个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `status` | status.py | - | 全局健康仪表板 (离线) |
| `health` | main.py | - | 离线健康检查 |
| `version` | main.py | - | 版本信息 |
| `doctor` | doctor.py | - | 系统诊断 (21项检查) |
| `init` | init_cmd.py | - | 初始化向导 |
| `daemon` | daemon_cmd.py | start/stop/status/logs | 守护进程管理 |
| `dashboard` | dashboard.py | - | TUI 实时仪表板 |
| `pulse` | pulse.py | - | URI 监控流 |
| `monitor` | - | - | pulse 别名 |

### 3.2 任务执行命令 (1个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `task` | task_cmd.py | submit/list/status/watch | 任务管理 + HEADLESS 模式 |

**HEADLESS 模式** (task_cmd.py:398):
```bash
bos task submit --headless --intent "..." --param key=value
```
- 无需守护进程
- 5秒超时
- 适合简单快速任务

### 3.3 角色系统命令 (2个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `possess` | main.py | --list | 角色附身 (交互式浏览器) |
| `unpossess` | main.py | - | 退出附身 |
| `roles` | roles.py | list/info | 角色定义管理 |

### 3.4 内存系统命令 (1个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `memory` | memory.py | tiers/stats/query/search/graph/export | 三层内存 + 知识图谱 |

**知识图谱子命令** (KG-UI):
- `search`: 语义搜索知识实体
- `graph`: 依赖可视化 + 中心度分析
- `export`: 导出 (markdown/json/csv)

### 3.5 开发工具命令 (1个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `dev` | dev_cmd.py | lint/test/check/health/audit/scan/validate/authority/catalog/contexts | 开发工具箱 |

### 3.6 插件管理命令 (2个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `plugin` | plugin.py | list/install/remove/info/search/publish/demo | SynapsePlugin 管理 |
| `plugins` | plugins.py | demo ⚠️ | 插件发现性扩展 (仅 demo) |

**⚠️ 问题**: `plugins` 命令注册失败，因为:
- `register_plugins_parser()` 试图扩展已有的 `plugin` 解析器
- 但 `plugin` 解析器在注册时没有子解析器
- 结果: `bos plugins` 返回 "unknown command"

### 3.7 群体/联邦命令 (2个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `swarm` | main.py | radar/nodes | 群体管理 |
| `federation` | federation.py | status/ping/connect/disconnect | 联邦管理 |

### 3.8 治理/工作流命令 (3个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `committee` | committee.py | list-domains/create/info/deliberate/adr | 委员会治理 |
| `conductor` | conductor_cmd.py | phase-plan/cycle-run/gate-review/cycle/status | 周期管理 |
| `workflow` | workflow_cmd.py | list/thinking/recommend/report | 工作流策略 |

### 3.9 其他命令 (9个)

| 命令 | 模块 | 子命令 | 功能 |
|------|------|--------|------|
| `call` | main.py | - | BOS URI 调用 |
| `results` | main.py | list/show | 执行结果查看 |
| `ask` | ask.py | - | 自然语言接口 |
| `tenant` | tenant.py | list/create/info/reset/set-quota | 多租户管理 |
| `harness` | harness.py | status/level | 成熟度雷达 |
| `migrate` | migrate.py | up/down/status/create | 数据库迁移 |
| `mcp` | mcp_cmd.py | start/stop/status | MCP 服务器 |
| `vision` | vision.py | - | 战略愿景提交 |
| `learn` | tutorial.py | --list/--reset | 交互式教程 |

---

## 4. 未注册命令 (潜在扩展点)

### 4.1 存在但未注册的模块

| 模块 | 文件 | 预期功能 | 状态 |
|------|------|----------|------|
| economy | economy.py | 经济系统 CLI (余额、转账、市场) | ⚠️ 未注册 |
| execution | execution.py | 执行引擎 CLI (worker 管理、任务历史) | ⚠️ 未注册 |
| governance | governance.py | 治理系统 CLI (审计、合规) | ⚠️ 未注册 |
| cluster_monitor | cluster_monitor.py | 集群监控仪表板 | ⚠️ 未注册 |
| avatar | avatar.py | 头像/角色配置 | ⚠️ 未注册 |

### 4.2 建议的缺失命令

基于 organs/ 目录分析，以下命令应该存在但缺失：

| 领域 | 建议命令 | 功能 | 优先级 |
|------|----------|------|--------|
| D-Economy | `bos economy` | 余额、转账、市场、质押 | 高 |
| D-Execution | `bos execution` | worker 管理、任务历史 | 高 |
| D-Immunity | `bos immunity` | 审计、合规、安全策略 | 中 |
| D-Governance | `bos governance` | ADR 管理、投票 | 中 |
| D-Genesis | `bos evolution` | 进化、 archetype 管理 | 低 |

---

## 5. 命令依赖分析

### 5.1 按守护进程依赖分类

**离线可用 (无需守护进程)**: 13个
- status, health, version, doctor, init
- dev (大部分)
- memory (tiers, stats, query - 离线模式)
- migrate
- learn
- harness (status/level)

**守护进程必需**: 19个
- daemon, task (非 headless), ask, possess/unpossess, call
- swarm, results
- federation, committee, conductor, workflow, tenant
- pulse, vision, dashboard
- mcp (部分功能)

**混合模式**: 2个
- task (headless 模式无需守护进程)
- memory (离线查询，daemon 交互可选)

### 5.2 按外部依赖分类

| 依赖 | 命令数 | 命令 |
|------|--------|------|
| 无外部依赖 | 13 | status, health, version, doctor, init, migrate, learn, dev (部分), memory (离线) |
| Rich (UI) | 25+ | 几乎所有命令 |
| httpx | 15+ | daemon 依赖命令 |
| yaml | 5+ | possess, vision, task (file mode) |
| click | 3+ | memory, task (watch) |
| sqlite3 | 2+ | memory, migrate |

---

## 6. 代码质量指标

### 6.1 模块元数据一致性

| 指标 | 数量 | 占比 |
|------|------|------|
| 有完整元数据头部 | 29/32 | 91% |
| 缺失元数据 | 3/32 | 9% (economy.py, execution.py, governance.py) |
| 符合架构标准 | 29/32 | 91% |

### 6.2 文档字符串覆盖率

| 模块 | 帮助文档 | 状态 |
|------|----------|------|
| main.py | ✅ 完整 | 所有命令有 description/epilog |
| task_cmd.py | ✅ 完整 | HEADLESS 模式已注释 |
| memory.py | ✅ 完整 | KG-UI 功能已注释 |
| plugin.py | ✅ 完整 | PRD-004 引用 |
| plugins.py | ✅ 完整 | PRD-004 引用 |

---

## 7. 已知问题

### 7.1 注册问题

| 问题 | 位置 | 影响 |
|------|------|------|
| `plugins` 命令不可用 | main.py:1416 | register_plugins_parser() 失败 |
| `plugin` 解析器无子解析器 | main.py:1413 | 导致 plugins 扩展失败 |

**修复建议**:
```python
# 在 register_plugin_parser() 中添加子解析器
plugin_subparsers = plugin_parser.add_subparsers(dest="plugin_cmd", required=True)
```

### 7.2 未注册模块

| 模块 | 文件 | 建议 |
|------|------|------|
| economy | economy.py | 注册为 `bos economy` |
| execution | execution.py | 注册为 `bos execution` 或合并到 `bos task` |
| governance | governance.py | 注册为 `bos governance` 或合并到 `bos committee` |

---

## 8. 扩展建议

### 8.1 短期改进 (P0)

1. **修复 `plugins` 命令**
   - 修改 `register_plugin_parser()` 添加子解析器
   - 或在 `register_plugins_parser()` 中创建独立的 `plugins` 命令

2. **注册缺失的核心命令**
   ```bash
   bos economy balance       # EU 余额查询
   bos execution workers      # Worker 列表
   ```

### 8.2 中期改进 (P1)

1. **命令分组**
   ```bash
   bos economy ...
   bos execution ...
   bos governance ...
   ```

2. **统一错误处理**
   - 所有命令遵循相同的错误格式
   - 统一的退出码规范

### 8.3 长期改进 (P2)

1. **插件系统增强**
   - 动态命令注册
   - 第三方命令支持

2. **自动文档生成**
   - 从 argparse 自动生成文档
   - 集成到 docs/ 目录

---

## 9. 统计摘要

| 指标 | 数值 |
|------|------|
| 总命令文件数 | 32 |
| 已注册命令数 | 32 |
| 未注册模块数 | 5 |
| 子命令总数 | ~80+ |
| 代码总行数 | ~15,000+ |
| 文档覆盖率 | 91% |

---

**报告结束**

生成时间: 2026-03-21 11:35 AM
下次更新: 当有新命令注册时
