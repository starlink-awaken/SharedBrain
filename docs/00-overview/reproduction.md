# SharedBrain B-OS 繁殖能力（Reproduction Capability）

**版本**: v5.5.0
**状态**: Phase 1 - 已实现
**所有者**: @Prime

---

## 📋 功能概述

B-OS 繁殖能力是 SharedBrain 数字生命进化（DLE）的核心特性之一，使 B-OS 实例能够：

1. **生成子实例** - 启动独立的 B-OS 子进程
2. **遗传配置** - 子实例继承父实例的配置和能力
3. **监控管理** - 父进程监控子进程健康状态
4. **优雅终止** - 支持子实例的优雅关闭

### 核心价值

- **可扩展性** - 动态生成实例应对负载增长
- **容错性** - 子实例故障不影响父实例
- **进化基础** - 为未来的变异和选择机制奠定基础

---

## 🚀 API 文档

### `OrganIncubator.spawn_instance(config: dict) -> int`

生成一个新的 B-OS 子实例。

**参数：**

```python
config = {
    "port": int,           # 必需 - 子实例 HTTP API 端口
    "memory_limit": str,   # 必需 - 内存限制，例如 "512M", "1G"
    "organs": list[str]    # 必需 - 激活的器官列表
}
```

**返回：**

- `int` - 子实例的进程 ID (PID)

**异常：**

- `ValueError` - 配置缺少必需字段
- `RuntimeError` - 启动子进程失败

**示例：**

```python
from organs.D_Genesis.organs.organ_incubator import OrganIncubator

incubator = OrganIncubator()

# 启动一个子实例
child_pid = incubator.spawn_instance({
    "port": 8081,
    "memory_limit": "512M",
    "organs": ["swarm", "knowledge_graph", "metabolic_monitor"]
})

print(f"子实例已启动，PID: {child_pid}")
```

---

### `OrganIncubator.list_child_instances() -> list[dict]`

列出所有已生成的子实例。

**返回：**

```python
[
    {
        "pid": int,              # 进程 ID
        "config": dict,          # 配置信息
        "started_at": str,       # 启动时间 (ISO 8601)
        "status": str            # 状态: "running" 或 "stopped"
    }
]
```

**示例：**

```python
children = incubator.list_child_instances()

for child in children:
    print(f"PID {child['pid']}: {child['status']}")
    print(f"  端口: {child['config']['port']}")
    print(f"  内存: {child['config']['memory_limit']}")
```

---

### `OrganIncubator.terminate_child_instance(child_pid: int) -> bool`

优雅终止子实例。

**参数：**

- `child_pid` (int) - 子实例的进程 ID

**返回：**

- `bool` - 终止成功返回 `True`，失败返回 `False`

**行为：**

1. 发送 `SIGTERM` 信号请求优雅关闭
2. 等待 1 秒让进程清理资源
3. 如果进程仍然存活，发送 `SIGKILL` 强制终止
4. 清理元数据文件和注册表

**示例：**

```python
# 终止特定的子实例
success = incubator.terminate_child_instance(child_pid)

if success:
    print("子实例已终止")
else:
    print("终止失败")
```

---

## ⚙️ 配置说明

### 多实例配置文件

`conf/multi-instance.yaml` 提供完整的多实例配置：

```yaml
# 父实例配置
parent:
  port: 7420
  memory_limit: "1G"
  cpu_limit: 2

# 子实例模板
child_template:
  base_port: 8081          # 子实例起始端口
  max_instances: 10        # 最大实例数
  default_memory: "512M"   # 默认内存
  default_organs:          # 默认激活的器官
    - swarm
    - knowledge_graph

# 自动伸缩
orchestration:
  auto_scaling:
    enabled: true
    min_instances: 1
    max_instances: 10
    scale_up_threshold_cpu: 80
```

### 环境变量

子实例启动时会设置以下环境变量：

| 变量 | 说明 | 示例 |
|------|------|------|
| `BOS_PARENT_PID` | 父实例 PID | `12345` |
| `BOS_CHILD_PORT` | 子实例端口 | `8081` |
| `BOS_MEMORY_LIMIT` | 内存限制 | `512M` |
| `BOS_ORGANS` | 激活的器官（逗号分隔） | `swarm,knowledge_graph` |

---

## 📖 使用示例

### 基本使用

```python
from organs.D_Genesis.organs.organ_incubator import OrganIncubator

# 1. 创建孵化器
incubator = OrganIncubator()

# 2. 启动子实例
child_pid = incubator.spawn_instance({
    "port": 8081,
    "memory_limit": "512M",
    "organs": ["swarm", "knowledge_graph"]
})

print(f"✅ 子实例已启动: PID {child_pid}")

# 3. 监控子实例
children = incubator.list_child_instances()
print(f"📊 当前运行 {len(children)} 个子实例")

# 4. 终止子实例
incubator.terminate_child_instance(child_pid)
print("🗑️  子实例已终止")
```

### 批量启动

```python
def spawn_cluster(incubator: OrganIncubator, count: int):
    """启动一组子实例形成集群。"""
    pids = []

    for i in range(count):
        pid = incubator.spawn_instance({
            "port": 8081 + i,           # 不同端口
            "memory_limit": "512M",
            "organs": ["swarm"]
        })
        pids.append(pid)
        print(f"✅ 实例 {i+1}/{count} 已启动 (PID: {pid})")

    return pids

# 启动 5 个实例
incubator = OrganIncubator()
cluster_pids = spawn_cluster(incubator, 5)
```

### 健康监控

```python
import time

def monitor_children(incubator: OrganIncubator, interval: int = 30):
    """定期监控子实例健康状态。"""
    while True:
        children = incubator.list_child_instances()

        running = sum(1 for c in children if c['status'] == 'running')
        stopped = sum(1 for c in children if c['status'] == 'stopped')

        print(f"📊 运行中: {running}, 已停止: {stopped}")

        # 检查意外停止的实例
        for child in children:
            if child['status'] == 'stopped':
                print(f"⚠️  实例 {child['pid']} 意外停止")

        time.sleep(interval)

# 启动监控线程
import threading
monitor_thread = threading.Thread(
    target=monitor_children,
    args=(incubator, 30),
    daemon=True
)
monitor_thread.start()
```

---

## 🔧 故障排查

### 问题：子实例启动失败

**症状：** `RuntimeError: Failed to spawn child instance`

**可能原因：**

1. **端口被占用** - 指定的端口已被其他进程使用
   ```bash
   # 检查端口占用
   lsof -i :8081
   ```

2. **权限不足** - 缺少执行权限
   ```bash
   # 检查文件权限
   ls -l nucleus/main.py
   ```

3. **资源不足** - 内存或 CPU 资源不够
   ```bash
   # 检查系统资源
   free -h
   top
   ```

**解决方案：**

- 更换可用端口
- 检查错误日志：`logs/incubator.log`
- 降低内存限制或关闭其他进程

---

### 问题：子实例无法通信

**症状：** 子实例启动但无法通过 API 访问

**排查步骤：**

1. **检查进程状态**
   ```bash
   ps aux | grep <child_pid>
   ```

2. **检查日志**
   ```bash
   tail -f logs/child_<child_pid>.log
   ```

3. **测试端口连通性**
   ```bash
   curl http://localhost:8081/health
   ```

---

## 📚 相关文档

- [多实例部署指南](../40-operations/multi-instance-deployment.md)
- [脐带协议设计](../../architecture/umbilical-protocol.md)
- [Docker 部署配置](../../deployment/docker-deployment.md)

---

## 🔄 变更历史

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| v5.5.0 | 2026-03-20 | Phase 1 实现：spawn_instance, list_child_instances, terminate_child_instance |
| v5.4.0 | 2026-03-15 | 设计文档和架构规划 |

---

**维护者**: @Team-Alpha
**最后更新**: 2026-03-20
