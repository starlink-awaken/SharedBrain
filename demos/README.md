---
Type: Document
Status: ACTIVE
Authority: demos/AGENTS.md
---
# 🚀 SharedBrain B-OS Demo Suite

> **Version**: 2.1.0 &nbsp;|&nbsp; **Status**: Production Ready &nbsp;|&nbsp; **Updated**: 2026-03-25

## Quick Start

```bash
# Run the full demo suite (~60 s, standalone, no daemon needed)
python demos/tools/run_all_demos.py

# Run a single category
python demos/07-industry-solutions/demo_60_64_industry.py
```

Requires Python ≥ 3.13 and `pip install -r requirements.txt`.

---

## Directory Structure

```
demos/
├── tools/                             # 🔧 工具脚本
│   ├── run_all_demos.py               # unified runner (pass/fail table)
│   ├── run_phase4_demo.py             # Phase 4 演示
│   ├── bootstrap.py                   # shared import helpers
│   └── bos_demo.py                    # B-OS 主演示
│
├── 01-quickstart/                     # system boot, CLI basics, first task
├── 02-core-scenarios/                 # agent lifecycle, economy, memory, immunity
├── 03-advanced/                       # multi-agent, symphony protocol, evolution
├── 04-integration/                    # full lifecycle, stress test
├── 05-benchmark/                      # latency & throughput baselines
├── 06-business-scenarios/             # dev workflow, CI/CD, team collab (real)
├── 07-industry-solutions/             # finance, healthcare, supply chain (real organs)
├── 08-troubleshooting/                # perf issues, memory leaks, timeouts
├── 09-integrations/                   # CLI, GitHub, Docker integration
├── 10-enterprise-solutions/           # digital transformation, IT modernization
├── 11-startup-solutions/              # MVP, growth, fundraising
├── 12-research-solutions/             # lab management, papers, collaboration
├── 13-government-solutions/           # e-government, smart city
├── 14-education-solutions/            # smart campus, online learning
│
├── examples/                          # 📦 示例代码
│   ├── demos/                         # 演示示例
│   ├── harness_v2/                    # 测试框架示例
│   └── root/                          # 系统级示例
│
├── experiments/                       # 🔬 实验性脚本
│   ├── attack_recursion_bomb.py       # 攻击递归炸弹测试
│   ├── spontaneous_refactoring.py     # 自发重构实验
│   ├── test_ego_engine.py             # ego 引擎测试
│   └── tests/                         # 功能验证测试 (15+ files)
│
├── uri_router/                        # URIRouter enhanced demo + metrics
├── tests/                             # demo 专项测试
├── RUN_ALL.sh                         # 一键运行脚本
└── README.md                          # 本文件
```

---

## Tools Directory (`tools/`)

工具脚本集合，用于运行和管理 demos：

| 脚本 | 用途 |
|------|------|
| `run_all_demos.py` | 运行所有 demo 并生成报告 |
| `run_phase4_demo.py` | Phase 4 功能演示 |
| `bootstrap.py` | 共享导入辅助函数 |
| `bos_demo.py` | B-OS 主演示脚本 |

---

## Feature Validation Tests (`experiments/tests/`)

The 15+ `test_*.py` files in `experiments/tests/` are **feature validation tests**, not
unit tests. They exercise specific subsystems (CRDT sync, DHT federation, ego
engine, etc.) and are kept here intentionally. Run them individually:

```bash
python demos/experiments/tests/test_ego_engine.py
python demos/experiments/tests/test_crdt_sync.py
python demos/experiments/tests/test_security_shield.py
```

---

## Experiments Directory (`experiments/`)

实验性脚本，包含攻击测试、重构实验等：

| 脚本 | 用途 |
|------|------|
| `attack_recursion_bomb.py` | 递归炸弹攻击测试 |
| `spontaneous_refactoring.py` | 自发重构实验 |
| `test_ego_engine.py` | Ego 引擎测试 |

---

## Daemon Requirements

| Category | Standalone | Needs Daemon |
|----------|:----------:|:------------:|
| 01–14 numbered demos | ✅ | — |
| `uri_router/` | ✅ | — |
| `examples/demos/activation_demo.py` | — | ✅ (port 7420) |
| `examples/demos/committee_flow_demo.py` | — | ✅ (port 7420) |
| `experiments/tests/test_dht_federation.py` | — | ✅ |
| `experiments/tests/test_federated_inference.py` | — | ✅ |

Start the daemon with `python bin/bos daemon start` before running daemon-dependent demos.

---

## Estimated Runtime

| Runner | Estimated Time |
|--------|---------------|
| `python demos/tools/run_all_demos.py` (full suite) | < 60 s |
| Single numbered demo (e.g. `07-industry`) | 2–10 s |
| `demos/experiments/tests/test_*.py` (individual) | 5–30 s each |

---

## Organization History

- **2026-03-25**: 重新组织目录结构
  - 创建 `tools/` 存放工具脚本
  - 创建 `experiments/` 存放实验和测试脚本
  - 整理 `examples/` 子目录

**Signed**: @Developer
**Version**: 2.1.0
