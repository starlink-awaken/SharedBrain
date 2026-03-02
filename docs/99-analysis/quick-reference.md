---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# SharedBrain 快速参考指南

## 常用命令

### 启动守护进程

```bash
# 启动 B-OS Daemon
python -m bin.bos_daemon.main
```

### 查看系统状态

```bash
# 查看系统心跳与负载
./bin/bos status

# 查询能量账本
./bin/bos call bos://economy/ledger/balance
```

### Agent 管理

```bash
# 启动 Agent
./bin/bos call bos://agent/kiro-cli/start

# 停止 Agent
./bin/bos call bos://agent/kiro-cli/stop

# 查看 Agent 状态
./bin/bos call bos://agent/kiro-cli/status
```

### Tool 调用

```bash
# 列出 Docker 容器
./bin/bos call bos://tool/docker/ps

# 列出 GitHub PR
./bin/bos call bos://tool/gh/list_prs
```

### URI 调用

```bash
# 查询执行系统状态
./bin/bos call bos://execution/status

# 获取执行日志
./bin/bos call bos://execution/log
```

## 核心概念速查

### 7-Chakra 架构

| 层级 | 名称 | 描述 |
|------|------|------|
| Z-Spore | 生命种子 | DNA、原型库、引擎 |
| Z-Core | 绝对集权 | 基因、意图、法律 |
| Z-Microkernel | 神经微内核 | 调度、路由、网关 |
| D-Execution | 执行域 | Agent 编排、工具调度 |
| D-Economy | 能量域 | EU 账本、Nectar 激励 |
| D-Memory | 记忆域 | 热存储、审计链、语义网 |
| D-Immunity | 免疫域 | 安全审计、威胁检测 |
| D-Genesis | 萌发域 | 系统自举、原型萃取 |
| D-Excretion | 排泄域 | 历史归档、垃圾回收 |

### BOS-URI 格式

```
bos://{Ring}/{Domain}/{Organ}:{Interface}
```

### Symphony 协议

4 阶段协同：Anchoring → Scaffolding → Implementation → Polishing

### Rule-R 能量守恒

所有动作在配额内执行。

## 常见问题

### 系统不启动

1. 检查守护进程是否运行
2. 查看 `bin/bos` 是否有执行权限
3. 查看日志文件

### Agent 不响应

1. 检查 Agent 状态
2. 查看执行日志
3. 尝试重启 Agent

### 工具调用失败

1. 检查工具配置文件是否正确
2. 查看工具参数格式
