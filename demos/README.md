---
Type: Document
Status: ACTIVE
Authority: demos/AGENTS.md
---
# 🚀 SharedBrain B-OS Demo 体系

> **版本**: 1.1.0
> **状态**: Production Ready
> **最后更新**: 2026-03-04

---

## 📋 目录结构

```
demos/
├── README.md                        # 本文档
├── RUN_ALL.sh                       # 一键运行所有 Demo
├── archive/                         # 存档目录（临时/旧文件）
│
├── 01-quickstart/                   # 快速开始
│   ├── demo_01_system_boot.py       # 系统启动
│   ├── demo_02_basic_cli.py         # 基础 CLI
│   └── demo_03_first_task.py        # 第一个任务
│
├── 02-core-scenarios/               # 核心场景
│   ├── README.md
│   ├── demo_10_agent_lifecycle.py   # Agent 生命周期
│   └── demo_11_14_core_scenarios.py # 核心场景集
│
├── 03-advanced/                     # 高级功能
│   └── demo_20_23_advanced.py       # 高级功能集
│
├── 04-integration/                  # 集成测试
│   └── demo_30_31_integration.py    # 集成测试集
│
├── 05-benchmark/                    # 性能基准
│   └── demo_40_41_benchmark.py      # 基准测试集
│
├── 06-business-scenarios/           # 业务场景
│   ├── README.md
│   ├── demo_50_54_business.py       # 业务场景集
│   └── demo_50_54_business_real.py  # 业务场景真实实现
│
├── 07-industry-solutions/           # 行业解决方案
│   └── demo_60_64_industry.py       # 行业解决方案集
│
├── 08-troubleshooting/              # 故障排查
│   └── demo_70_74_troubleshooting.py # 故障排查集
│
├── 09-integrations/                 # 集成方案
│   └── demo_80_84_integrations.py   # 集成方案集
│
├── 10-enterprise-solutions/        # 企业解决方案
│   └── demo_90_94_enterprise.py     # 企业解决方案集
│
├── 11-startup-solutions/           # 初创企业解决方案
│   └── demo_100_104_startup.py     # 初创企业方案集
│
├── 12-research-solutions/           # 研究解决方案
│   └── demo_110_114_research.py     # 研究方案集
│
├── 13-government-solutions/        # 政府解决方案
│   └── demo_120_124_government.py   # 政府方案集
│
└── 14-education-solutions/          # 教育解决方案
    └── demo_130_134_education.py    # 教育方案集
```

---

## 🎯 Demo 分类

### Level 1: 快速开始 (5-10 分钟)

|| Demo | 描述 | 运行时间 |
||------|------|----------|
|| `demo_01_system_boot.py` | 系统启动演示 | 1 分钟 |
|| `demo_02_basic_cli.py` | 基础 CLI 操作 | 2 分钟 |
|| `demo_03_first_task.py` | 第一个任务执行 | 3 分钟 |

### Level 2: 核心场景 (15-30 分钟)

|| Demo | 描述 | 运行时间 |
||------|------|----------|
|| `demo_10_agent_lifecycle.py` | Agent 完整生命周期 | 5 分钟 |
|| `demo_11_14_core_scenarios.py` | 核心场景集（任务执行、经济代谢、记忆系统、免疫响应） | 20 分钟 |

### Level 3: 高级功能 (30-60 分钟)

|| Demo | 描述 | 运行时间 |
||------|------|----------|
|| `demo_20_23_advanced.py` | 高级功能集（多 Agent 协同、交响乐协议、演化循环、混沌韧性） | 45 分钟 |

### Level 4: 集成测试 (60+ 分钟)

|| Demo | 描述 | 运行时间 |
||------|------|----------|
|| `demo_30_31_integration.py` | 集成测试集（完整生命周期、压力测试） | 60 分钟 |

### Level 5: 性能基准 (15-30 分钟)

|| Demo | 描述 | 运行时间 |
||------|------|----------|
|| `demo_40_41_benchmark.py` | 基准测试集（延迟基准、吞吐量基准） | 20 分钟 |

### Level 6: 业务场景 (30-60 分钟)

|| Demo | 描述 | 运行时间 |
||------|------|----------|
|| `demo_50_54_business.py` | 业务场景集 | 30 分钟 |
|| `demo_50_54_business_real.py` | 业务场景真实实现 | 40 分钟 |

### Level 7: 行业解决方案 (60+ 分钟)

|| Demo | 描述 | 运行时间 |
||------|------|----------|
|| `demo_60_64_industry.py` | 行业解决方案集 | 60 分钟 |
|| `demo_70_74_troubleshooting.py` | 故障排查集 | 30 分钟 |
|| `demo_80_84_integrations.py` | 集成方案集 | 45 分钟 |
|| `demo_90_94_enterprise.py` | 企业解决方案集 | 60 分钟 |
|| `demo_100_104_startup.py` | 初创企业解决方案集 | 50 分钟 |
|| `demo_110_114_research.py` | 研究解决方案集 | 60 分钟 |
|| `demo_120_124_government.py` | 政府解决方案集 | 60 分钟 |
|| `demo_130_134_education.py` | 教育解决方案集 | 60 分钟 |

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

---

## 📊 Demo 运维体系

### 监控指标

|| 指标 | 阈值 | 告警 |
||------|------|------|
|| Demo 通过率 | >95% | <90% 告警 |
|| 平均运行时间 | < 预期 20% | >50% 告警 |
|| 内存使用 | <2GB | >4GB 告警 |
|| CPU 使用 | <80% | >95% 告警 |

### 问题排查

|| 问题 | 检查项 | 解决方案 |
||------|--------|----------|
|| Demo 失败 | 依赖版本 | `pip install -r requirements.txt` |
|| 超时 | 系统负载 | 降低并发数 |
|| 内存溢出 | 内存限制 | 增加内存或减少数据量 |
|| 性能下降 | 基准对比 | 查看性能回归报告 |

---

## 📖 文档索引

|| 文档 | 路径 | 描述 |
||------|------|------|
|| 快速开始 | `01-quickstart/` | 5 分钟上手 |
|| 核心场景 | `02-core-scenarios/` | 核心功能演示 |
|| 高级功能 | `03-advanced/` | 高级特性 |
|| 集成测试 | `04-integration/` | 集成测试套件 |
|| 性能基准 | `05-benchmark/` | 性能基准测试 |
|| 业务场景 | `06-business-scenarios/` | 业务场景应用 |
|| 行业方案 | `07-14/` | 各行业解决方案 |

---

## 🎯 使用场景

### 场景 1: 新用户上手

```bash
# 1. 运行快速开始
cd demos/01-quickstart
python3 demo_01_system_boot.py
python3 demo_02_basic_cli.py
python3 demo_03_first_task.py
```

### 场景 2: 功能验证

```bash
# 运行核心场景测试
cd demos/02-core-scenarios
python3 demo_10_agent_lifecycle.py
python3 demo_11_14_core_scenarios.py
```

### 场景 3: 性能测试

```bash
# 运行性能基准
cd demos/05-benchmark
python3 demo_40_41_benchmark.py
```

### 场景 4: 回归测试

```bash
# 运行完整回归测试
cd demos
./RUN_ALL.sh --all
```

---

## 🔧 运维脚本

|| 脚本 | 用途 | 频率 |
||------|------|------|
|| `RUN_ALL.sh` | 运行所有 Demo | 按需 |

---

## 📞 支持与反馈

### 问题报告

```bash
# 提交问题
# https://github.com/starlink-awaken/SharedBrain/issues
```

---

**签署**: @Developer
**日期**: 2026-03-04
**版本**: 1.1.0
**状态**: Production Ready
