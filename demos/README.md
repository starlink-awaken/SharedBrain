---
Type: Document
Status: ACTIVE
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
# 🚀 SharedBrain B-OS Demo Suite

> **Version**: 2.1.0 &nbsp;|&nbsp; **Status**: Production Ready &nbsp;|&nbsp; **Updated**: 2026-03-26

## Quick Start

```bash
# Run the full demo suite (~60 s, standalone, no daemon needed)
python docs/archive/legacy_20260428/demos/tools/run_all_demos.py

# Run a single category
python docs/archive/legacy_20260428/demos/07-industry-solutions/demo_60_64_industry.py
```

Requires Python ≥ 3.13 and `pip install -r requirements.txt`.

---

## Directory Structure

```
docs/archive/legacy_20260428/demos/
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
├── docs/archive/legacy_20260428/examples/                          # 📦 示例代码
│   ├── docs/archive/legacy_20260428/demos/                         # 演示示例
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
| `governance_cockpit_demo_flow.py` | Governance cockpit bundle → consumer 演示串联脚本 |
| `governance_cockpit_demo_runner.py` | Governance cockpit consumer 产物一键生成脚本 |

另外，统一总 runner 现在也会带一条内置的 governance cockpit demo step，
用最小 manifest 自动验证：

- bundle manifest 契约
- consumer overview
- consumer HTML / JSON 产物生成
- local possession / local command 本地控制语义能否一路进入 consumer 产物

如果你只想回归这条新链，不想把 01-14 全跑一遍，直接用：

```bash
python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list
python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit
./demos/RUN_ALL.sh --list
./demos/RUN_ALL.sh --only governance-cockpit
```

## Governance Cockpit Consumer Example

如果你已经用 `bos governance cockpit --snapshot --html --bundle-dir ...` 生成了 demo bundle，
现在可以直接用这个最小 consumer 验证上层接入：

```bash
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --json /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --task-id task-a /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --html-summary /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --html-summary --output /tmp/cockpit-summary.html /tmp/cockpit-demo/manifest.json
```

它会直接读取 `manifest.json`，输出：

- site 元信息
- 首页摘要
- index / primary 页面入口
- task 页面映射
- 本地附身态摘要（如果 bundle 带了 `local_possession`）
- 本地控制命令（如果 bundle 带了 `local_command`，例如 `bos unpossess`）

如果你想把它串进别的脚本或 demo 流程，直接用 `--json` 就行，不用再解析终端文本。
如果你只想盯一个 task，就加 `--task-id <task-id>`，这样它会只输出那个 task 的页面映射、hero 信息，以及相关本地附身态/本地控制命令。
如果你想验证“只靠 manifest 不靠 bundle task 页”也能出展示面，就用 `--html-summary`。
如果你想把这个轻量展示页直接落盘分享，就加 `--output <file>`。

如果你想把 “bundle 生成结果 → manifest consumer → 轻量 HTML summary” 串成一把跑通，
直接用：

```bash
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py --task-id task-a /tmp/cockpit-demo
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py --json --task-id task-a /tmp/cockpit-demo
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo --html-out /tmp/cockpit-flow.html
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_runner.py /tmp/cockpit-demo
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_runner.py --task-id task-a /tmp/cockpit-demo
```

如果你想直接把 bundle 变成一套可分享的 consumer 产物，而不是自己拼 flow + consumer，
直接用 runner：

- 会打印 overview
- 会生成 `consumer-summary.html`
- 会生成 `consumer-summary.json`
- 如果 manifest 里带了 `local_possession / local_command`，这些本地控制语义也会一起进入 overview / HTML / JSON 产物

## Governance Cockpit Copy-Paste Flow

如果你想从零开始一把跑完整个 Governance Cockpit demo 流，直接照抄下面这段：

```bash
bos governance cockpit \
  --task-id task-a \
  --snapshot --html \
  --bundle-dir /tmp/cockpit-demo \
  --bundle-tasks task-b

python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_runner.py /tmp/cockpit-demo
python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_runner.py --task-id task-a /tmp/cockpit-demo
```

跑完以后，你会同时拿到：

- bundle 页：`/tmp/cockpit-demo/index.html`
- task 页：`/tmp/cockpit-demo/task-a.html`
- 机器可读入口：`/tmp/cockpit-demo/manifest.json`
- consumer summary：`/tmp/cockpit-demo/consumer-analysis/analysis/artifacts/consumer-summary.html`
- consumer JSON：`/tmp/cockpit-demo/consumer-analysis/analysis/artifacts/consumer-summary.json`

---

## Feature Validation Tests (`experiments/tests/`)

The 15+ `test_*.py` files in `experiments/tests/` are **feature validation tests**, not
unit tests. They exercise specific subsystems (CRDT sync, DHT federation, ego
engine, etc.) and are kept here intentionally. Run them individually:

```bash
python docs/archive/legacy_20260428/demos/experiments/tests/test_ego_engine.py
python docs/archive/legacy_20260428/demos/experiments/tests/test_crdt_sync.py
python docs/archive/legacy_20260428/demos/experiments/tests/test_security_shield.py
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
| `docs/archive/legacy_20260428/examples/demos/activation_demo.py` | — | ✅ (port 7420) |
| `docs/archive/legacy_20260428/examples/demos/committee_flow_demo.py` | — | ✅ (port 7420) |
| `experiments/tests/test_dht_federation.py` | — | ✅ |
| `experiments/tests/test_federated_inference.py` | — | ✅ |

Start the daemon with `python bin/bos daemon start` before running daemon-dependent demos.

---

## Estimated Runtime

| Runner | Estimated Time |
|--------|---------------|
| `python docs/archive/legacy_20260428/demos/tools/run_all_demos.py` (full suite) | < 60 s |
| Single numbered demo (e.g. `07-industry`) | 2–10 s |
| `docs/archive/legacy_20260428/demos/experiments/tests/test_*.py` (individual) | 5–30 s each |

---

## Organization History

- **2026-03-25**: 重新组织目录结构
  - 创建 `tools/` 存放工具脚本
  - 创建 `experiments/` 存放实验和测试脚本
  - 整理 `docs/archive/legacy_20260428/examples/` 子目录

**Signed**: @Developer
**Version**: 2.1.0
