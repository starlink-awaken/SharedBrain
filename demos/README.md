---
Type: Document
Status: ACTIVE
Authority: demos/AGENTS.md
---
# 🚀 SharedBrain B-OS Demo Suite

> **Version**: 2.0.0 &nbsp;|&nbsp; **Status**: Production Ready &nbsp;|&nbsp; **Updated**: 2026-07-12

## Quick Start

```bash
# Run the full demo suite (~60 s, standalone, no daemon needed)
python demos/run_all_demos.py

# Run a single category
python demos/07-industry-solutions/demo_60_64_industry.py
```

Requires Python ≥ 3.13 and `pip install -r requirements.txt`.

---

## Directory Structure

```
demos/
├── run_all_demos.py                   # ← unified runner (pass/fail table)
├── bootstrap.py                       # shared import helpers
├── README.md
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
├── uri_router/                        # URIRouter enhanced demo + metrics
├── examples/                          # standalone example scripts
├── test_*.py  (15 files)              # feature validation tests (not unit tests)
└── tests/benchmark/                   # benchmark harness
```

### Feature Validation Tests (`test_*.py`)

The 15 `test_*.py` files at the demos root are **feature validation tests**, not
unit tests. They exercise specific subsystems (CRDT sync, DHT federation, ego
engine, etc.) and are kept here intentionally. Run them individually:

```bash
python demos/test_ego_engine.py
python demos/test_crdt_sync.py
```

---

## Daemon Requirements

| Category | Standalone | Needs Daemon |
|----------|:----------:|:------------:|
| 01–14 numbered demos | ✅ | — |
| `uri_router/` | ✅ | — |
| `examples/activation_demo.py` | — | ✅ (port 7420) |
| `examples/committee_flow_demo.py` | — | ✅ (port 7420) |
| `test_dht_federation.py` | — | ✅ |
| `test_federated_inference.py` | — | ✅ |

Start the daemon with `python bin/bos daemon start` before running daemon-dependent demos.

---

## Estimated Runtime

| Runner | Estimated Time |
|--------|---------------|
| `python demos/run_all_demos.py` (full suite) | < 60 s |
| Single numbered demo (e.g. `07-industry`) | 2–10 s |
| `demos/test_*.py` (individual) | 5–30 s each |

---

**Signed**: @Developer
**Version**: 2.0.0
