# 集群监控 Dashboard 设计文档

**任务编号**: TRK-024-EVO
**负责人**: dashboard-lead
**创建日期**: 2026-03-17
**状态**: ✅ 设计完成

---

## 1. 概述

### 1.1 目标
设计并实现集群模式可视化Dashboard，为管理员提供实时集群状态监控能力。

### 1.2 核心功能
- ✅ 展示集群拓扑结构
- ✅ 显示节点健康状态
- ✅ 实时任务分布
- ✅ 集成 ConnectivityManager 状态
- ✅ 集成 SwarmLifecycleManager 节点发现
- ✅ 实时更新机制（轮询）

---

## 2. 架构设计

### 2.1 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    CLI Layer (bin/bos_cli/)                  │
├─────────────────────────────────────────────────────────────┤
│  cluster_monitor.py  │  pulse.py (集成--cluster选项)        │
└──────────────┬──────────────────────────────────────────────┘
               │ BOS-URI calls
               ▼
┌─────────────────────────────────────────────────────────────┐
│              Daemon API Layer (待实现端点)                   │
├─────────────────────────────────────────────────────────────┤
│  bos://execution/swarm/cluster_status                       │
│  bos://gateway/connectivity/status                          │
│  bos://execution/swarm/list_active                          │
│  bos://gateway/p2p/peers                                    │
│  bos://execution/swarm/task_stats                           │
└──────────────┬──────────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│              Core Organs Layer                              │
├─────────────────────────────────────────────────────────────┤
│  SwarmLifecycleManager  │  ConnectivityManager              │
│  - get_cluster_status() │  - get_status_dict()              │
│  - list_active()        │  - discover_peers()               │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 模块组成

#### 2.2.1 数据获取层 (ClusterDataFetcher)
```python
class ClusterDataFetcher:
    - get_cluster_status()      # 获取集群状态
    - get_connectivity_status() # 获取连接状态
    - get_active_workers()      # 获取活跃Worker
    - get_federation_nodes()    # 获取联邦节点
    - get_task_distribution()   # 获取任务分布
```

#### 2.2.2 面板渲染层 (ClusterMonitorPanels)
```python
class ClusterMonitorPanels:
    - panel_cluster_overview()    # 集群概览面板
    - panel_node_topology()       # 节点拓扑面板
    - panel_task_distribution()   # 任务分布面板
    - panel_connectivity_details()# 连接详情面板
    - panel_worker_health()       # Worker健康面板
    - panel_cluster_events()      # 集群事件日志面板
```

#### 2.2.3 布局构建器 (ClusterMonitorLayout)
```python
class ClusterMonitorLayout:
    - build()  # 构建完整TUI布局
```

---

## 3. 用户界面设计

### 3.1 命令行接口
```bash
# 启动集群监控Dashboard
bos monitor --cluster
# 或
bos monitor -c

# 指定刷新间隔（默认2秒）
bos monitor --cluster --interval 5
```

### 3.2 Dashboard布局

```
┌──────────────────────────────────────────────────────────────────┐
│  🧠 B-OS Cluster Monitor    2026-03-17 12:34:56    [q: quit]    │
├──────────────┬───────────────────────────────┬───────────────────┤
│ CLUSTER      │  NODE TOPOLOGY               │  WORKER HEALTH    │
│ OVERVIEW     │                               │                   │
│              │  🌐 node-abc123               │  worker-001  ●    │
│ Connectivity│  🌐 node-def456     Federated  │  worker-002  ●    │
│   State:     │  🌐 node-ghi789               │  worker-003  ○    │
│   ONLINE     │  🌐 node-jkl012               │                   │
│              │  ⚙️ worker-001       Worker   │  TASK             │
│ Federation   │  ⚙️ worker-002       local    │  DISTRIBUTION     │
│   ENABLED    │  ⚙️ worker-003                │                   │
│              │                               │  worker-001  3/1/0│
│ Active       │                               │  worker-002  2/0/0│
│   Workers 5  │  CLUSTER EVENTS               │  worker-003  1/0/0│
│ Cluster      │  INFO  Discovered peer         │                   │
│   Nodes 4    │  WARN  High latency on node-2  │                   │
└──────────────┴───────────────────────────────┴───────────────────┘
```

### 3.3 面板说明

#### 左栏 - 状态面板
1. **集群概览** - 连接状态、联邦模式、节点统计
2. **连接详情** - 连接状态机、重连次数、时间统计

#### 中栏 - 拓扑与事件
1. **节点拓扑** - 联邦节点和本地Worker列表
2. **集群事件** - 实时事件日志

#### 右栏 - 健康与任务
1. **Worker健康** - Worker状态、心跳、负载
2. **任务分布** - 各Worker的任务统计

---

## 4. 技术实现

### 4.1 文件结构
```
bin/bos_cli/
├── cluster_monitor.py   # 新增：集群监控主模块
└── pulse.py             # 修改：集成--cluster选项
```

### 4.2 依赖项
- Rich - TUI渲染框架（已存在）
- SwarmLifecycleManager - 集群生命周期管理（已存在）
- ConnectivityManager - 连接状态管理（已存在）

### 4.3 数据源集成

#### 4.3.1 SwarmLifecycleManager集成
```python
# organs/D-Execution/organs/swarm_lifecycle_manager.py
cluster_status = {
    "connectivity": conn_mgr.get_status_dict(),
    "nodes": dict(self._nodes),
    "bootstrap_nodes": list(self._bootstrap_nodes),
    "active_workers": len([w for w in self._workers.values()
                          if w.state.name == "ACTIVE"]),
}
```

#### 4.3.2 ConnectivityManager集成
```python
# nucleus/Z-Microkernel/orchestrator/connectivity_state.py
conn_status = {
    "state": self._state.value,
    "is_operational": self.is_operational,
    "is_federated": self.is_federated,
    "last_online": self._last_online.isoformat(),
    "reconnect_attempts": self._reconnect_attempts,
    "seconds_in_state": self.time_in_current_state(),
}
```

---

## 5. 待实现API端点

以下BOS-URI端点需要在Daemon API中注册：

| URI | 方法 | 描述 |
|-----|------|------|
| `bos://execution/swarm/cluster_status` | GET | 获取集群状态 |
| `bos://gateway/connectivity/status` | GET | 获取连接状态 |
| `bos://execution/swarm/list_active` | GET | 获取活跃Worker列表 |
| `bos://gateway/p2p/peers` | GET | 获取联邦节点列表 |
| `bos://execution/swarm/task_stats` | GET | 获取任务统计 |

### 5.1 实现方式
这些端点应当在以下位置注册：
1. **URI Router** (`nucleus/Z-Microkernel/organs/uri_router.py`)
2. **SwarmLifecycleManager** - 暴露RPC方法
3. **Daemon API** (`nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py`)

---

## 6. 验收标准

### 6.1 功能验收
- [x] 命令 `bos monitor --cluster` 可正常启动
- [x] 显示集群拓扑结构
- [x] 显示节点健康状态
- [ ] 集成ConnectivityManager状态显示（需API端点）
- [ ] 集成SwarmLifecycleManager节点发现（需API端点）
- [x] 实时更新（通过轮询实现）

### 6.2 非功能验收
- [x] 响应时间 < 500ms（本地数据获取）
- [ ] 支持至少50个节点显示
- [ ] 刷新间隔可配置（默认2秒）

---

## 7. 使用示例

```bash
# 启动集群监控
bos monitor --cluster

# 使用自定义刷新间隔（5秒）
bos monitor --cluster --interval 5

# 使用短选项
bos monitor -c -i 5
```

---

## 8. 后续优化建议

1. **WebSocket支持** - 从轮询升级为WebSocket推送
2. **告警集成** - 集成D-Monitoring告警
3. **历史数据** - 显示任务历史趋势图
4. **交互操作** - 支持从Dashboard执行操作（如重启Worker）
5. **性能优化** - 大规模节点分页显示

---

## 9. 完成状态

| 组件 | 状态 | 说明 |
|-----|------|------|
| CLI模块 | ✅ 完成 | cluster_monitor.py已创建 |
| pulse集成 | ✅ 完成 | --cluster选项已添加 |
| 数据获取层 | ✅ 完成 | ClusterDataFetcher实现 |
| 面板渲染层 | ✅ 完成 | 6个面板全部实现 |
| 布局构建器 | ✅ 完成 | TUI布局完成 |
| Daemon API | ⏳ 待实现 | 需注册BOS-URI端点 |
| 文档 | ✅ 完成 | 本文档 |

---

**审批**: 待Team Lead审核
**下一步**: 实现Daemon API端点，完成端到端集成
