# BOS-URI 术语索引

> B-OS 内部 URI 路由表和 API 参考

## URI 格式

```
bos://<Organ>/<Path>/<Action>
```

| 组件 | 说明 |
|------|------|
| `bos://` | 协议前缀 |
| `Organ` | 器官名称 (如 economy, execution, memory) |
| `Path` | 功能路径 |
| `Action` | 操作动作 |

---

## Economy (经济系统)

| URI | 方法 | 说明 |
|-----|------|------|
| `bos://economy/ledger/balance` | GET | 查询 EU 余额 |
| `bos://economy/ledger/stats` | GET | 经济统计 |
| `bos://economy/transfer` | POST | EU 转账 |
| `bos://economy/quota` | GET | 租户配额 |

---

## Execution (执行引擎)

| URI | 方法 | 说明 |
|-----|------|------|
| `bos://execution/intent/digest` | POST | 提交任务 |
| `bos://execution/task/list` | GET | 任务列表 |
| `bos://execution/task/status/<id>` | GET | 任务状态 |
| `bos://execution/swarm/radar` | POST | Worker 雷达 |
| `bos://execution/log` | POST | 执行日志 |
| `bos://execution/results` | GET | 执行结果 |

---

## Memory (记忆系统)

| URI | 方法 | 说明 |
|-----|------|------|
| `bos://memory/fact_graph/query` | POST | 事实图谱查询 |
| `bos://memory/fact_graph/add` | POST | 添加事实 |
| `bos://memory/holo/read` | GET | 全息存储读取 |
| `bos://memory/holo/write` | POST | 全息存储写入 |
| `bos://memory/stats` | GET | 记忆统计 |

---

## Gateway (网关)

| URI | 方法 | 说明 |
|-----|------|------|
| `bos://gateway/nodes` | GET | 节点列表 |
| `bos://gateway/connect` | POST | 连接节点 |
| `bos://gateway/disconnect` | POST | 断开节点 |
| `bos://gateway/ping` | POST | 连通性测试 |

---

## Health (健康检查)

| URI | 方法 | 说明 |
|-----|------|------|
| `bos://health` | GET | 系统健康状态 |
| `bos://health/detailed` | GET | 详细健康状态 |

---

## Session (会话管理)

| URI | 方法 | 说明 |
|-----|------|------|
| `bos://session/create` | POST | 创建会话 |
| `bos://session/status` | GET | 会话状态 |
| `bos://session/terminate` | POST | 终止会话 |

---

## 使用示例

### CLI 调用

```bash
# 查询 EU 余额
bos call bos://economy/ledger/balance

# 提交任务
bos call bos://execution/intent/digest \
  --payload '{"intent": "分析代码质量"}'

# 查询记忆
bos call bos://memory/fact_graph/query \
  --payload '{"entity": "B-OS", "depth": 1}'
```

### NL 路由 (bos ask)

`bos ask` 命令使用自然语言路由器自动映射查询到对应 URI：

| 自然语言 | 路由目标 |
|----------|----------|
| "系统状态如何" | `GET /health` |
| "EU 余额多少" | `POST bos://economy/ledger/balance` |
| "提交一个任务" | `POST bos://execution/intent/digest` |
| "查看 Worker" | `POST bos://execution/swarm/radar` |
| "查询我的记忆" | `POST bos://memory/fact_graph/query` |
| "最近发生了什么" | `POST bos://execution/log` |

---

*最后更新：2026-03-21*
