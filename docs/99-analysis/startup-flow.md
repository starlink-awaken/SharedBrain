---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# SharedBrain 系统启动流程

## 启动 B-OS Daemon

```bash
# 在独立终端运行守护进程
python -m bin.bos_daemon.main
```

守护进程启动后：
1. DNA 加载：从 `nucleus/Z-Spore/dna/` 加载核心基因
2. 原型库加载：从 `nucleus/Z-Spore/archetypes/` 加载 Worker 和 Tool 原型
3. 微内核初始化：初始化 Syscall Gateway, Cognitive Bus, Task Orchestrator
4. 器官挂载：挂载 6 个 D-Domains
5. Agent 启动：根据 Worker 原型启动 Agent Workers
6. 工具注册：注册所有可用的 CLI Tools

## Agent 启动流程

```
User Request
    │
    ▼
bos_cli call "bos://agent/{agent_id}/start"
    │
    ▼
D-Execution
    │
    ▼
URIRouter.call()
    │
    ▼
D-Execution.AgentOrchestrator.start_agent()
    │
    ├─ 1. 验证原型存在
    ├─ 2. 执行代谢检查
    ├─ 3. 创建 Agent 实例
    ├─ 4. 启动线程
    └─ 5. 返回 instance_id
    │
    ▼
Response: {"status": "success", "instance_id": "..."}
```

## Tool 调用流程

```
User Request
    │
    ▼
bos_cli call "bos://tool/{tool_id}/{action}"
    │
    ▼
D-Execution
    │
    ▼
URIRouter.call()
    │
    ▼
D-Execution.ToolDispatcher.call()
    │
    ├─ 1. 验证工具存在
    ├─ 2. 验证动作存在
    ├─ 3. 执行代谢检查
    ├─ 4. 参数替换
    ├─ 5. 执行命令
    └─ 6. 解析输出
    │
    ▼
Response: {"status": "success", "data": [...]}
```

## 系统状态查询

```bash
# 查看系统心跳与负载
./bin/bos status

# 查询能量账本
./bin/bos call bos://economy/ledger/balance
```

## 工作流程总结

1. **启动阶段**：DNA 加载 → 原型库加载 → 微内核初始化 → 器官挂载 → Agent 启动 → 工具注册
2. **运行阶段**：Agent 调用 → Tool 调用 → 协调执行 → 结果返回
3. **监控阶段**：状态查询 → 日志查看 → 性能监控
