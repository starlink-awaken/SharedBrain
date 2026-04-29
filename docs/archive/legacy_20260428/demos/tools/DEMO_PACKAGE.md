---
Type: Document
Status: ACTIVE
Authority: docs/exec-plans/p10-product-ops-plan.md
Layer: L3
Summary: >
  P10 demo package guide — maps every demo bundle to its purpose, prerequisites,
  and expected output. Includes the three new example files added in P10.
---

# B-OS P10 Demo & Example Package

> **Version**: 5.5.0 (P10 target)
> **Updated**: 2026-06-10
> **Entry point**: `docs/archive/legacy_20260428/demos/RUN_ALL.sh` — shell wrapper entry
> **Unified runner**: `python docs/archive/legacy_20260428/demos/tools/run_all_demos.py` — includes the built-in governance cockpit validation step

---

## Quick Start (3 commands)

```bash
# 1. Install (one-time)
pip install -e .

# 2. Start daemon
python3 -m bin.bos_daemon.main &

# 3. Run the quickstart demo (no LLM key required)
python3 docs/archive/legacy_20260428/demos/examples/activation_demo.py
```

Expected output:
```
🐋 B-OS v5.5.0 — daemon online (port 7420)
📤 Submitting task: "Hello, B-OS"
⏳ Waiting for result...
✅ Task done in 1.2s
   Trace hops: 4 (Gateway → Execution → Memory → Economy)
   EU consumed: 9 | Nectar earned: +3 | Net: -6 EU
   Result: "Hello from B-OS! I am alive and routing."
🧠 Stored to NKS memory: task_abc123

🎉 Wow event: energy_earn (+3 EU Nectar)
```

---

## Demo Bundles

| # | Bundle | Purpose | LLM Key? | Time |
|---|--------|---------|---------|------|
| 01 | quickstart | System boot + basic CLI | No | 2 min |
| 02 | core-scenarios | Agent lifecycle, synapse mesh | No | 5 min |
| 03 | advanced | Symphony protocol, possession mode | No | 8 min |
| 04 | integration | Multi-domain cross-calls | No | 5 min |
| 05 | benchmark | EU efficiency scoring | No | 3 min |
| 06 | business-scenarios | Real-world workflows | Optional¹ | 10 min |
| 07 | industry-solutions | Vertical use cases | Optional¹ | 12 min |
| 08 | troubleshooting | Error recovery scripts | No | 5 min |
| 09 | integrations | MCP/P2P/Federation | Optional² | 8 min |
| 10 | enterprise-solutions | Multi-node scenarios | No | 10 min |
| 11 | startup-solutions | Rapid prototyping | Optional¹ | 8 min |
| 12 | research-solutions | Knowledge synthesis | Optional¹ | 10 min |
| 13 | government-solutions | Compliance & audit | No | 8 min |
| 14 | education-solutions | Teaching/learning flows | No | 7 min |

¹ Falls back to mock responses if no `BOS_LLM_KEY` set (`--dry-run` mode)
² Requires peer node reachable for federation demos

---

## New Examples (P10)

### `docs/archive/legacy_20260428/demos/examples/activation_demo.py` — The Wow in 60 Seconds

**What it demonstrates**: The complete activation loop without any LLM key.
Submits a task via the HTTP API, polls until done, prints EU economics, queries NKS.

**Prerequisites**: Daemon running (`python3 -m bin.bos_daemon.main`)

**Run**:
```bash
python3 docs/archive/legacy_20260428/demos/examples/activation_demo.py
```

**What you see**:
- Daemon health check (port 8080)
- Task submission (port 7420 API)
- Live poll until DONE
- Trace hop count
- EU consumed / Nectar earned
- NKS memory write confirmation
- Wow event if Nectar > EU consumed

---

### `docs/archive/legacy_20260428/demos/examples/feedback_loop_demo.py` — The Closed Loop

**What it demonstrates**: How a task outcome feeds into the governance loop —
from execution → EU accounting → evolution metrics → committee signal.

**Prerequisites**: Daemon running; `data/db/core/` writable

**Run**:
```bash
python3 docs/archive/legacy_20260428/demos/examples/feedback_loop_demo.py
```

**What you see**:
- System fingerprint before (EU balance, tasks run, domains online)
- Task submission + completion
- Evolution metrics delta
- Weekly summary JSON update
- Committee signal: "1 new data point available for evolution-report"

---

### `docs/archive/legacy_20260428/demos/examples/committee_flow_demo.py` — Governance in Action

**What it demonstrates**: The full committee deliberation cycle using the
`./bos committee` CLI commands and `D_Governance` organ.

**Prerequisites**: Daemon running

**Run**:
```bash
python3 docs/archive/legacy_20260428/demos/examples/committee_flow_demo.py
# or step-by-step via CLI:
./bos committee create --title "Test Proposal" --type feature
./bos committee deliberate --id <id> --position approve --reason "looks good"
./bos committee vote --id <id>
```

**What you see**:
- Proposal created with ID
- Deliberation items added
- Vote counted
- ADR output (if consensus reached)
- Committee decision wow event emitted

---

## `docs/archive/legacy_20260428/demos/RUN_ALL.sh` — Full Suite

> 当前壳脚本仍然负责传统 demo 目录的分级运行。
> 如果要跑包含 governance cockpit demo step 的统一套件，请直接用：
>
> ```bash
> python docs/archive/legacy_20260428/demos/tools/run_all_demos.py
> ```

如果只想单独回归 cockpit 这条线：

```bash
python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list
python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit
bash docs/archive/legacy_20260428/demos/RUN_ALL.sh --list
bash docs/archive/legacy_20260428/demos/RUN_ALL.sh --only governance-cockpit
```

**P10 changes**:
- Pre-flight check: verifies daemon health before any demo runs
- Per-bundle timing and EU consumption
- Pass/fail per bundle (non-zero exit = fail, counted)
- Final summary line

**Governance Cockpit add-on**:
- Unified Python runner now includes a built-in `governance-cockpit` step
- The step seeds a tiny manifest bundle, then runs the cockpit demo runner
- Expected consumer artifacts include:
  - `consumer-summary.html`
  - `consumer-summary.json`
- The runner also verifies local control semantics can survive end-to-end:
  - `local_possession`
  - `local_command` (for example `bos unpossess`)

**Expected output (P10)**:
```
🐋 B-OS Demo Suite v5.5.0
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Pre-flight: daemon health... ✅  doctor... ✅

Running 14 demo bundles...
  01-quickstart           ✅  1.2s   9 EU
  02-core-scenarios       ✅  3.8s  42 EU
  03-advanced             ✅  5.1s  67 EU
  04-integration          ✅  4.2s  55 EU
  05-benchmark            ✅  2.9s  18 EU  [efficiency: 94%]
  06-business-scenarios   ✅  7.3s  89 EU  [dry-run: no LLM key]
  07-industry-solutions   ✅  8.9s 112 EU  [dry-run: no LLM key]
  08-troubleshooting      ✅  4.4s  22 EU
  09-integrations         ✅  6.1s  78 EU
  10-enterprise-solutions ✅  7.8s  95 EU
  11-startup-solutions    ✅  5.6s  71 EU  [dry-run: no LLM key]
  12-research-solutions   ✅  6.2s  83 EU  [dry-run: no LLM key]
  13-government-solutions ✅  5.9s  61 EU
  14-education-solutions  ✅  4.8s  47 EU
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
14/14 passed | 849 EU consumed | 73.2s total
```

---

## Demo Development Rules

When adding or modifying demos:

1. **Every demo must work without LLM key** — add `--dry-run` path with mock responses
2. **Every demo pre-checks daemon health** — call `GET http://localhost:8080/health` first
3. **Every demo prints EU consumed** — read from response or `/metrics` endpoint
4. **Every demo cleans up after itself** — no leftover tasks, no temp files
5. **Every demo has a docstring** with: what it shows, prerequisites, expected output

Template for new demos:
```python
#!/usr/bin/env python3
"""
Demo: [Name]
Shows: [1-sentence what it demonstrates]
Requires: [Daemon running / LLM key / etc.]
Run: python3 docs/archive/legacy_20260428/demos/[path]/[file].py
"""
import sys
import requests

DAEMON_URL = "http://localhost:7420"
HEALTH_URL = "http://localhost:8080/health"


def check_daemon() -> bool:
    try:
        r = requests.get(HEALTH_URL, timeout=3)
        return r.json().get("status") == "ok"
    except Exception:
        return False


def main() -> int:
    if not check_daemon():
        print("❌ Daemon not running. Start with: python3 -m bin.bos_daemon.main")
        return 1

    # ... demo logic ...

    return 0


if __name__ == "__main__":
    sys.exit(main())
```

---

*Maintained by: @Omega (CGO)*
*Cross-reference: `docs/exec-plans/p10-product-ops-plan.md` Part 2*
