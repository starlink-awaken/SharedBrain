# SharedBrain B-OS 使用指南

**生成日期**: 2026-04-28
**系统版本**: v8.0.0-OMEGA
**适用对象**: 新用户、开发者、运维人员

---

## 🎯 快速开始

### 前置条件

```bash
# 检查 Python 版本（需要 3.13+）
python3 --version

# 检查项目目录
cd /Volumes/Workspace/SharedBrain
ls -la
```

### 三步启动

```bash
# 步骤 1: 初始化系统
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon init

# 步骤 2: 启动守护进程
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon daemon start

# 步骤 3: 检查系统健康
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon health
```

---

## 📚 核心功能使用

### 1. 知识收割（D-Harvest）

**用途**: 从外部数据源收集知识并存储到知识库

```bash
# 查看收割状态
python3 -m organs.D-Harvest.cli status

# 配置数据源
vim config/harvest/sources.yaml

# 执行单次收割
python3 -m organs.D-Harvest.cli run

# 异步收割（后台执行）
python3 -m organs.D-Harvest.cli run --async

# 查看收割历史
python3 -m organs.D-Harvest.cli history
```

**数据源类型**:
- Web: 网页内容
- API: REST API
- File: 本地文件

### 2. 知识查询（D-Memory）

**用途**: 查询和管理知识图谱

```bash
# 语义搜索
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon memory search "查询内容"

# 查看知识节点
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon memory node <node_id>

# 列出最近更新
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon memory recent
```

### 3. 任务执行（D-Execution）

**用途**: 执行和管理分布式任务

```bash
# 创建任务
python3 -m organs.D-Execution.cli create "任务描述"

# 查看任务状态
python3 -m organs.D-Execution.cli status <task_id>

# 列出活跃任务
python3 -m organs.D-Execution.cli list
```

---

## 🌐 联邦功能

### 联邦部署

```bash
# 1. 配置联邦参数
vim config/federation.yaml

# 2. 启动 P2P 发现
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon federation start

# 3. 查看联邦节点
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon federation peers

# 4. 同步状态
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon federation sync
```

### CRDT 同步

```bash
# 查看同步状态
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon crdt status

# 手动触发同步
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon crdt sync
```

### 4. Omega 模块（v8.0.0-OMEGA）

以下模块在 v8.0.0-OMEGA 中引入，提供联邦级高级能力：

#### FederatedHealingCoordinator（D-Gateway）

**用途**: 共识驱动的跨节点联邦治愈协调器，通过仲裁投票、超时生命周期管理和结构化广播完成跨节点治愈补丁分发。

```bash
# 查看治愈协调状态
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon federation healing-status
```

**源码**: `organs/D-Gateway/organs/federated_healing_bridge.py`

#### TopologyGraph（D-Monitoring）

**用途**: 维护实时、线程安全的神经网络拓扑图，追踪节点（器官、Worker、对等体、网关）和边（数据流、控制、联邦、治愈），支持脉冲追踪和 EU 能量流核算。

```bash
# 查看拓扑图状态
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon topology status
```

**源码**: `organs/D-Monitoring/organs/topology_graph.py`

#### FederatedAMM（D-Economy）

**用途**: 联邦自动做市商——跨节点价格发现、共识定价、拥塞感知附加费和套利检测，服务于 B-OS 经济域的资源定价。

```bash
# 查看联邦 AMM 状态
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon economy amm-status
```

**源码**: `organs/D-Economy/organs/federated_amm.py`

#### FaultTolerancePolicy（D-Logos）

**用途**: 基于 SOUL 公理的自适应容错策略引擎，为 B-OS 器官提供可配置的故障评估、模式决策和策略管理。

```bash
# 查看容错策略
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon logos fault-policy
```

**源码**: `organs/D-Logos/organs/fault_tolerance_policy.py`

---

## 🔧 系统管理

### 健康检查

```bash
# 系统健康度
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon health

# 组件状态
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon status

# 详细诊断
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon diagnose
```

### 日志管理

```bash
# 查看实时日志
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon logs

# 查看错误日志
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon logs --error

# 导出日志
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon logs --export /tmp/analysis/logs/
```

### 监控指标

```bash
# 查看 Prometheus 指标
curl http://localhost:8080/metrics

# 查看 Grafana 仪表盘
open http://localhost:3000
```

---

## 🛠️ 开发者指南

### 测试

```bash
# 运行单元测试
python3 -m pytest tests/unit/ -q --override-ini="addopts="

# 运行集成测试
python3 -m pytest tests/integration/ -v

# 查看测试覆盖率
python3 -m pytest --cov=nucleus --cov=organs
```

### 调试

```bash
# 启用调试模式
export BOS_DEBUG=true
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon daemon start

# 查看详细日志
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon logs --verbose
```

### 开发环境

```bash
# 使用 Docker 快速启动
cd deployment
docker-compose up -d

# 查看容器状态
docker-compose ps

# 进入容器 shell
docker-compose exec bos bash
```

---

## 📖 学习路径

### 入门级

1. 阅读 `README.md`
2. 运行 `init` 初始化系统
3. 执行 `learn list` 查看学习内容
4. 完成基础教程

### 中级

1. 配置知识收割源
2. 执行第一次知识收割
3. 查询知识图谱
4. 创建简单任务

### 高级

1. 配置联邦网络
2. 实现自定义连接器
3. 开发自定义器官
4. 参与联邦治理

---

## ⚠️ 常见问题

### 守护进程无法启动

```bash
# 检查端口占用
lsof -i :7420
lsof -i :7421

# 检查日志
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon diagnose

# 重置系统
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon reset
```

### 知识收割失败

```bash
# 检查数据源配置
cat config/harvest/sources.yaml

# 查看收割日志
python3 -m organs.D-Harvest.cli logs

# 重试收割
python3 -m organs.D-Harvest.cli retry
```

### 性能问题

```bash
# 查看系统资源
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon monitor

# 清理缓存
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon cache clear

# 优化数据库
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon db optimize
```

---

## 📞 获取帮助

```bash
# 查看帮助信息
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon --help

# 查看特定命令帮助
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon <command> --help

# 查看系统信息
python3 -m nucleus.Z-Microkernel.infrastructure.bos_daemon info
```

---

*Generated by SharedBrain DeepInit*
*Version: 8.0.0-OMEGA | Updated: 2026-04-28*
