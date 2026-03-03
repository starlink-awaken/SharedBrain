# 🚀 SharedBrain B-OS Demo 体系

> **版本**: 1.0.0  
> **状态**: Production Ready  
> **最后更新**: 2026-03-03

---

## 📋 目录结构

```
demos/
├── README.md                        # 本文档
├── RUN_ALL.sh                       # 一键运行所有 Demo
├── health_check.sh                  # 健康检查脚本
│
├── 01-quickstart/                   # 快速开始
│   ├── README.md
│   ├── demo_01_system_boot.py       # 系统启动
│   ├── demo_02_basic_cli.py         # 基础 CLI
│   └── demo_03_first_task.py        # 第一个任务
│
├── 02-core-scenarios/               # 核心场景
│   ├── README.md
│   ├── demo_10_agent_lifecycle.py   # Agent 生命周期
│   ├── demo_11_task_execution.py    # 任务执行
│   ├── demo_12_economy_metabolism.py # 经济代谢
│   ├── demo_13_memory_system.py     # 记忆系统
│   └── demo_14_immunity_response.py # 免疫响应
│
├── 03-advanced/                     # 高级功能
│   ├── README.md
│   ├── demo_20_multi_agent.py       # 多 Agent 协同
│   ├── demo_21_symphony_protocol.py # 交响乐协议
│   ├── demo_22_evolution_cycle.py   # 演化循环
│   └── demo_23_chaos_resilience.py  # 混沌韧性
│
├── 04-integration/                  # 集成测试
│   ├── README.md
│   ├── demo_30_full_lifecycle.py    # 完整生命周期
│   └── demo_31_stress_test.py       # 压力测试
│
└── 05-benchmark/                    # 性能基准
    ├── README.md
    ├── demo_40_latency.py           # 延迟基准
    └── demo_41_throughput.py        # 吞吐量基准
```

---

## 🎯 Demo 分类

### Level 1: 快速开始 (5-10 分钟)

| Demo | 描述 | 运行时间 |
|------|------|----------|
| `demo_01_system_boot.py` | 系统启动演示 | 1 分钟 |
| `demo_02_basic_cli.py` | 基础 CLI 操作 | 2 分钟 |
| `demo_03_first_task.py` | 第一个任务执行 | 3 分钟 |

### Level 2: 核心场景 (15-30 分钟)

| Demo | 描述 | 运行时间 |
|------|------|----------|
| `demo_10_agent_lifecycle.py` | Agent 完整生命周期 | 5 分钟 |
| `demo_11_task_execution.py` | 任务执行流程 | 5 分钟 |
| `demo_12_economy_metabolism.py` | 经济代谢系统 | 5 分钟 |
| `demo_13_memory_system.py` | 六层记忆系统 | 5 分钟 |
| `demo_14_immunity_response.py` | 免疫系统响应 | 5 分钟 |

### Level 3: 高级功能 (30-60 分钟)

| Demo | 描述 | 运行时间 |
|------|------|----------|
| `demo_20_multi_agent.py` | 多 Agent 协同 | 10 分钟 |
| `demo_21_symphony_protocol.py` | 交响乐协议 | 15 分钟 |
| `demo_22_evolution_cycle.py` | 演化循环 | 15 分钟 |
| `demo_23_chaos_resilience.py` | 混沌韧性测试 | 15 分钟 |

### Level 4: 集成测试 (60+ 分钟)

| Demo | 描述 | 运行时间 |
|------|------|----------|
| `demo_30_full_lifecycle.py` | 完整生命周期 | 30 分钟 |
| `demo_31_stress_test.py` | 压力测试 | 30 分钟 |

### Level 5: 性能基准 (15-30 分钟)

| Demo | 描述 | 运行时间 |
|------|------|----------|
| `demo_40_latency.py` | 延迟基准测试 | 10 分钟 |
| `demo_41_throughput.py` | 吞吐量基准测试 | 10 分钟 |

---

## 🚀 快速开始

### 前置条件

```bash
# 1. Python 3.10+
python3 --version

# 2. 安装依赖
pip install -r requirements.txt

# 3. 验证安装
python3 -c "import sys; print(f'Python: {sys.version}')"
```

### 运行 Demo

```bash
# 方式 1: 运行单个 Demo
cd demos/01-quickstart
python3 demo_01_system_boot.py

# 方式 2: 运行整个类别
cd demos
./RUN_ALL.sh --level 1

# 方式 3: 一键运行所有
cd demos
./RUN_ALL.sh --all
```

### 健康检查

```bash
# 运行健康检查
./health_check.sh

# 预期输出:
# ✅ Python 版本正确
# ✅ 依赖已安装
# ✅ 目录结构完整
# ✅ 配置文件有效
```

---

## 📊 Demo 运维体系

### 监控指标

| 指标 | 阈值 | 告警 |
|------|------|------|
| Demo 通过率 | >95% | <90% 告警 |
| 平均运行时间 | < 预期 20% | >50% 告警 |
| 内存使用 | <2GB | >4GB 告警 |
| CPU 使用 | <80% | >95% 告警 |

### 自动化运维

```bash
# 每日健康检查
0 8 * * * /path/to/demos/health_check.sh

# 每周完整测试
0 2 * * 0 /path/to/demos/RUN_ALL.sh --all

# 性能基准对比
0 3 * * * /path/to/demos/05-benchmark/run_benchmark.sh
```

### 问题排查

| 问题 | 检查项 | 解决方案 |
|------|--------|----------|
| Demo 失败 | 依赖版本 | `pip install -r requirements.txt` |
| 超时 | 系统负载 | 降低并发数 |
| 内存溢出 | 内存限制 | 增加内存或减少数据量 |
| 性能下降 | 基准对比 | 查看性能回归报告 |

---

## 📖 文档索引

| 文档 | 路径 | 描述 |
|------|------|------|
| 快速开始 | `01-quickstart/README.md` | 5 分钟上手 |
| 核心场景 | `02-core-scenarios/README.md` | 核心功能演示 |
| 高级功能 | `03-advanced/README.md` | 高级特性 |
| 集成测试 | `04-integration/README.md` | 集成测试套件 |
| 性能基准 | `05-benchmark/README.md` | 性能基准测试 |

---

## 🎯 使用场景

### 场景 1: 新用户上手

```bash
# 1. 运行快速开始
cd demos/01-quickstart
python3 demo_01_system_boot.py
python3 demo_02_basic_cli.py
python3 demo_03_first_task.py

# 2. 查看结果
cat data/output/*.json
```

### 场景 2: 功能验证

```bash
# 运行核心场景测试
cd demos/02-core-scenarios
./run_all.sh

# 查看验证报告
cat reports/validation_report.md
```

### 场景 3: 性能测试

```bash
# 运行性能基准
cd demos/05-benchmark
python3 demo_40_latency.py
python3 demo_41_throughput.py

# 对比历史数据
cat baseline/performance_history.json
```

### 场景 4: 回归测试

```bash
# 运行完整回归测试
cd demos
./RUN_ALL.sh --regression

# 查看回归报告
cat reports/regression_report.md
```

---

## 🔧 运维脚本

| 脚本 | 用途 | 频率 |
|------|------|------|
| `RUN_ALL.sh` | 运行所有 Demo | 按需 |
| `health_check.sh` | 健康检查 | 每日 |
| `cleanup.sh` | 清理临时文件 | 每周 |
| `backup.sh` | 备份数据 | 每周 |
| `report.sh` | 生成报告 | 每次运行后 |

---

## 📞 支持与反馈

### 问题报告

```bash
# 收集诊断信息
./health_check.sh --diagnose > diagnosis.txt

# 提交问题
# https://github.com/starlink-awaken/SharedBrain/issues
```

### 性能反馈

```bash
# 提交性能数据
cat reports/performance_report.json

# 对比基准
cat baseline/performance_baseline.json
```

---

**签署**: @Developer  
**日期**: 2026-03-03  
**版本**: 1.0.0  
**状态**: Production Ready
