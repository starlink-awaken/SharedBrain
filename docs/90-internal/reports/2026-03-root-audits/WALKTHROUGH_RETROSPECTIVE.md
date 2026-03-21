# SharedBrain B-OS 核心功能演练复盘报告

## 1. 演练概览
时间：2026-03-21
测试环境：Darwin (Mac-mini)
目标：真实走查 `bin/bos` 命令行下的全量功能模块，验证微内核基础设施、P2P 联邦、自主演化以及知识集成链路的稳定性。

## 2. 功能走查记录

### 2.1 启动与环境检测
*   **`bos init / bos doctor`**：环境自检通过，依赖检查全部绿灯。系统成熟度检测 21 项全 Pass（`doctor` 命令稳定）。
*   **`bos daemon start`**：成功以守护进程模式启动。心跳（Heartbeat）与 API 服务器正常监听。
*   **`bos status`**：全局看板正常输出，展示了 Domain 12/13 的 100% 覆盖率与在线状态。

### 2.2 监控与脉冲
*   **`bos pulse / monitor`**：能够准确拦截到系统底层的调用（如 `task/list` 和 `ledger/consume`）。
    *   *问题修复*：演练中发现 `bos pulse` 在渲染表格时由于遗留了废弃参数 `box_style="SIMPLE"` 导致崩溃，已通过更新 `create_table` 调用规范当场修复。

### 2.3 知识图谱与记忆
*   **`bos memory stats`**：数据分布呈现（Hot/Warm/Cold Tier）正常，能够正确反映出记忆系统的工作负荷。
*   **`bos ask`**：NLP 到 BOS-URI 的映射解析路由工作正常。能够正确地将自然语言转化为 `bos://economy/ledger/balance`。
    *   *问题修复*：发现 `ask.py` 遗漏了 `bos_call` 函数的导入导致抛错，已就地修复并验证通过。

### 2.4 任务与执行引擎（关键阻断发现）
*   **`bos task submit`**：成功接收意图并持久化至任务队列（状态流转为 DECOMPOSED/Queued）。
*   **`bos swarm radar`**：能够正确发现并回显各层级的 Worker 配置（包括 Claude、Opencode 等外部算力）。
*   **执行引擎异常 (数据库断层)**：
    *   **现象**：提交的任务一直处于 `Queued`（未被 Worker 拉取），系统呈现为没有处理任何任务的“空转”状态。
    *   **根因剖析**：由于项目持续迭代而产生的局部数据库状态割裂。`bos task submit` 会调用 `AgentOrchestrator`，其向传统的 `visions`/`tasks` 表（通过手工 SQL）写入数据。而此时 `bos_daemon` 内挂载的高性能 `LocalWorker`，已经切向了较新的 `TaskStore`（读写 `task_records` 表）。两者虽然操作同一个文件 `tasks.db`，却在各自操作不同的数据表。
    *   **影响**：导致 B-OS 执行引擎“脱节”，前端提交的任务无法到达后端执行流。

## 3. 遗留缺陷汇总 (Issue Log)
1.  **[High] Task Database Divergence**：`AgentOrchestrator` 未同步到基于 `TaskStore` 的持久化范式。导致 `bos task submit` 与 `LocalWorker` 表结构不匹配。
2.  **[Low] CLI 启动告警**：执行 `bos` 命令时频繁提示 `<frozen runpy>:128: RuntimeWarning: 'bin.bos_cli.main' found in sys.modules`。由于自举启动脚本 `bin/bos` 封装中的 `runpy.run_module` 导致模块重复引入告警。
3.  **[Low] Uptime 显示异常**：`bos daemon status` 输出 `Uptime: Nones`，原因是 JSON 反序列化后对未成功获取时间戳的空值进行了字符串拼接。

## 4. 架构师结语
SharedBrain 目前的**外围监控、通信总线、自治防御盾 (Immunity) 以及宏观架构**已经非常强壮。它通过了所有模块的探针测试，甚至拥有完备的脉冲监控（`bos pulse`）。

但如同所有经历了高速重构的大型单体生命一样，**微观执行层存在局部的器官排异**（即 `TaskStore` 与 `AgentOrchestrator` 的断代问题）。
**下一步演化优先级（Next Steps）**：
- 在 `TECHNICAL_DEBT.md` 中立项，进行一次“执行层数据范式统一（TaskStore Alignment）”，将所有操作收敛到 `task_records`。
- 修复 `runpy` 告警以提升 CLI 体验的无暇感。
- 完成前述修复后，SharedBrain 将能够再次无缝执行从意图理解到代码修复的全量工作。