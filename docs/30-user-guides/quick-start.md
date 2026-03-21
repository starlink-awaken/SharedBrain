# B-OS 快速入门指南

> 5 分钟上手 SharedBrain B-OS

## 第一步：检查系统状态

```bash
# 查看系统健康状态
bos status

# 运行全面诊断
bos doctor
```

## 第二步：启动守护进程

```bash
# 启动守护进程（必需！）
bos daemon start

# 查看守护进程状态
bos daemon status
```

## 第三步：提交第一个任务

```bash
# 提交一个简单任务
bos task submit --intent "列出当前目录下所有 Python 文件"

# 查看任务列表
bos task list

# 获取执行结果
bos results list
```

## 第四步：探索核心功能

```bash
# 查看 Worker 状态
bos swarm radar

# 查询记忆
bos memory query "B-OS"

# 使用自然语言接口
bos ask "系统状态如何？"

# 查看 EU 余额
bos economy balance
```

## 第五步：学习完整教程

```bash
# 交互式教程
bos learn

# 列出所有教程
bos learn --list

# 深度学习
bos learn daemon    # 守护进程教程
bos learn swarm    # Swarm 分布式教程
bos learn memory   # HoloMemory 记忆教程
bos learn federation  # Federation 网络教程
```

## 常用命令速查

| 命令 | 说明 |
|------|------|
| `bos status` | 系统健康状态 |
| `bos doctor` | 全面诊断 |
| `bos daemon start` | 启动守护进程 |
| `bos task submit --intent "..."` | 提交任务 |
| `bos results list` | 查看执行结果 |
| `bos swarm radar` | Worker 状态 |
| `bos memory query <实体>` | 查询记忆 |
| `bos learn` | 交互式教程 |
| `bos dashboard` | 可视化面板 |

## 下一步

- 查看 [B-OS 术语表](35-glossary.md) 了解核心概念
- 阅读 [CLI 用户指南](33-cli-guide.md) 掌握所有命令
- 探索 [架构文档](../20-architecture/) 深入理解系统设计

---

*祝使用愉快！*
