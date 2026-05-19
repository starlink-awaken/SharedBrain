---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Domain: docs/01-users/01-getting-started
Summary: Five-minute quick start for the first successful SharedBrain B-OS workflow.
Tags:
- quickstart
- onboarding
- cli
- daemon
---

## 0. 形式化摘要 ≝

```logic
Document(QuickStart) :
    Define(Goal)    : 帮助新用户在最短路径内完成首次成功 CLI / daemon 体验
    Define(Scope)   : 安装依赖、初始化工作区、验证本地 CLI 与 daemon 主链路
□ (First_Success ↔ User_can_init_and_observe_a_real_BOS_workflow)
Constraint: "[!!] Prefer verified commands over aspirational examples"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户要“快速跑通”项目时优先使用本页，再跳转到 CLI Guide 或 Deployment Guide 获取细节。
>
> **使用时机**:
> 1. 新用户首次上手项目
> 2. 需要复现 README 中的最短成功路径
>
> **禁止行为**:
> - 不要把本页当作完整命令参考；复杂参数请转到 CLI 文档



# B-OS Quickstart

> Get up and running with SharedBrain B-OS in 5 minutes.

**Prerequisites:** Python 3.13+, the repo cloned and core dependencies installed.

```bash
cd "$(git rev-parse --show-toplevel)"  # or: cd /path/to/SharedBrain
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements/core.txt
```

## Step 1 — Offline bootstrap

```bash
bin/bos init     # bootstrap workspace and symlinks
bin/bos doctor   # full self-diagnosis with fix hints
```

> `bin/bos init`, `bin/bos doctor`, `bin/bos status`, `bin/bos health`, `bin/bos task list`,
> and `bin/bos memory query` work without the daemon. The next step crosses into daemon-backed
> workflows.

## Step 2 — Daemon-backed first success

```bash
bin/bos daemon start
bin/bos task submit --intent "Summarise the current repository status" --yes
bin/bos task list
bin/bos task status <task_id>
bin/bos results show <task_id>
bin/bos pulse --follow
```

> **Default operator path**: this quickstart stays on the runtime core path because it is the
> most mature surface today. Dashboard, frontend, and demo flows are lower-maturity surfaces;
> use them after you have validated the CLI + daemon baseline.

If a daemon-backed command reports that approval is required, stay on the approval surface:

```bash
bin/bos approval pending --limit 10
bin/bos approval show <proposal_id>
bin/bos approval submit <proposal_id> --approver you --reason "looks good"
```

## Advanced Build-From-Scratch Examples

The rest of this guide is for developers who want to understand the internal building blocks.

## What You'll Build

| Task | Time | What You Learn |
|------|------|----------------|
| [Task 1](#task-1--hello-world-through-the-synapse-mesh) | ~2 min | Envelopes, registry, router, receipts |
| [Task 2](#task-2--create-a-simple-organ) | ~2 min | Organ structure, HoloMemory, OrganIncubator |
| [Task 3](#task-3--query-d-memory-with-the-unified-api) | ~1 min | MemoryGateway, token-based access, semantic search |
## Task 2 — Create a Simple Organ

Build a tiny `NotepadOrgan` — an organ that stores and retrieves short text notes — and
wire it up through `OrganIncubator`.

### What happens under the hood

1. Write a class with `write_note()` and `read_note()` methods.
2. Register the class with `OrganIncubator`.
3. `incubate()` instantiates and starts it, tracking state as `RUNNING`.
4. Use the live instance just like any Python object.
5. Call `health_check()` and `dispose()` for lifecycle management.

### Complete code — run this as `quickstart_task2.py`

```python
#!/usr/bin/env python3
"""
Task 2: Create a simple organ and manage it with OrganIncubator.
Run with: python quickstart_task2.py
"""
import sqlite3
import uuid
from pathlib import Path

from organs.D_Genesis.organs.organ_incubator import OrganIncubator, OrganState


# ── 1. Define the organ class ──────────────────────────────────────────────

class NotepadOrgan:
    """
    A minimal organ that persists short text notes to SQLite.
    """

    def __init__(self, db_path: str | None = None):
        path = db_path or str(Path.home() / ".bos" / "notepad.db")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id    TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                body  TEXT NOT NULL
            )
        """)
        self._conn.commit()
        print(f"   NotepadOrgan initialised at {path}")

    def write_note(self, title: str, body: str) -> str:
        """Store a note; returns its generated ID."""
        note_id = str(uuid.uuid4())[:8]
        self._conn.execute(
            "INSERT INTO notes (id, title, body) VALUES (?,?,?)",
            (note_id, title, body),
        )
        self._conn.commit()
        return note_id

    def read_note(self, note_id: str) -> dict | None:
        """Return a note by ID, or None if not found."""
        row = self._conn.execute(
            "SELECT id, title, body FROM notes WHERE id = ?",
            (note_id,),
        ).fetchone()
        return {"id": row[0], "title": row[1], "body": row[2]} if row else None

    def list_notes(self) -> list[dict]:
        """Return all notes."""
        rows = self._conn.execute(
            "SELECT id, title, body FROM notes ORDER BY rowid DESC"
        ).fetchall()
        return [{"id": r[0], "title": r[1], "body": r[2]} for r in rows]


# ── 2. Register and incubate ───────────────────────────────────────────────

incubator = OrganIncubator()

incubator.register(
    organ_id="notepad",
    organ_class=NotepadOrgan,
    metadata={
        "description": "Lightweight note storage organ",
        "version": "1.0.0",
    },
)
print("✅ NotepadOrgan class registered")

# Incubate (instantiates the class and marks it RUNNING)
notepad: NotepadOrgan = incubator.incubate("notepad")
state = incubator.get_status("notepad")
print(f"🏃 Organ state: {state}")   # OrganState.RUNNING


# ── 3. Use the live organ instance ─────────────────────────────────────────

note_id_1 = notepad.write_note(
    title="B-OS First Impressions",
    body="The Synapse mesh makes routing elegant. Love the EU budget concept.",
)
note_id_2 = notepad.write_note(
    title="D-Logging Organ",
    body="Implement the D-Logging organ next.",
)
print(f"\n📝 Wrote note 1: {note_id_1}")
print(f"📝 Wrote note 2: {note_id_2}")

# Read back
note = notepad.read_note(note_id_1)
print(f"\n📖 Read back note 1:")
print(f"   Title : {note['title']}")
print(f"   Body  : {note['body']}")

# List all
all_notes = notepad.list_notes()
print(f"\n📚 Total notes stored: {len(all_notes)}")
for n in all_notes:
    print(f"   [{n['id']}] {n['title']}")


# ── 4. Health check ────────────────────────────────────────────────────────

health = incubator.health_check("notepad")
print(f"\n🩺 Health check: {health}")

# List all organs managed by this incubator
for organ_info in incubator.list_organs():
    print(f"   Organ: {organ_info['organ_id']} — {organ_info.get('state', 'unknown')}")


# ── 5. Dispose ─────────────────────────────────────────────────────────────

incubator.dispose("notepad")
final_state = incubator.get_status("notepad")
print(f"\n🧹 Disposed. Final state: {final_state}")   # OrganState.DISPOSED
```

### Expected output

```
   NotepadOrgan initialised at ~/.bos/notepad.db
✅ NotepadOrgan class registered
🏃 Organ state: OrganState.RUNNING

📝 Wrote note 1: a1b2c3d4
📝 Wrote note 2: e5f6a7b8

📖 Read back note 1:
   Title : B-OS First Impressions
   Body  : The Synapse mesh makes routing elegant. Love the EU budget concept.

📚 Total notes stored: 2
   [e5f6a7b8] D-Logging Organ
   [a1b2c3d4] B-OS First Impressions

🩺 Health check: {'organ_id': 'notepad', 'state': 'RUNNING', ...}
   Organ: notepad — RUNNING

🧹 Disposed. Final state: OrganState.DISPOSED
```
## What's Next?

| Goal | Where to look |
|------|--------------|
| Full API reference | API Reference |
| Dashboard 2.0 API | Dashboard API |
| Smart Assistant API | Assistant API |
| In-depth developer guide | Developer Guide |
| Architecture diagrams | Architecture |
| CLI tool reference | CLI Guide |
| Contributing guidelines | `CONTRIBUTING.md` |
| System soul / mission | `docs/archive/root_cleanup_20260428/SOUL.md` |

## New in v5.5.0 — Try Dashboard 2.0 & Smart Assistant

### Dashboard 2.0

Real-time monitoring with <10ms load time:

```bash
# Open dashboard in browser
open http://localhost:7420/dashboard-v2/

# Or use the CLI TUI
bin/bos dashboard --view overview
```

Features:
- Live metrics from all organs (D-Execution, D-Harvest, D-Gateway, D-Voice)
- WebSocket streaming for real-time updates
- Intelligent alerting with configurable rules

### Smart Assistant

Natural language interface for B-OS:

```bash
# Start interactive assistant mode
bin/bos assistant --interactive

# Or send a single command
bin/bos assistant "What's the status of D-Harvest?"
```

Try these commands:
- `"Hello"` — Greeting
- `"What's the system status?"` — Overall health
- `"What is D-Execution?"` — Organ information
- `"Start D-Gateway"` — Execute action (requires operator role)
- `"help"` — List available commands

### Suggested Exploration Order

1. **Read** `docs/archive/root_cleanup_20260428/SOUL.md` — understand what B-OS is trying to become.
2. **Study** `docs/20-architecture/` — see how the Seven Chakras fit together.
3. **Implement** a real organ that solves a problem you have.
4. **Write tests first** — TDD is non-negotiable in B-OS.
5. **Submit a PR** — see `CONTRIBUTING.md` for standards.
### Troubleshoot 1 — Daemon fails to start

**Symptom:** `bos daemon start` hangs, times out, or immediately exits with:

If daemon won't start, run `bin/bos doctor` first.

```
Connection refused
```

or
```
daemon already running
```

**Diagnosis:**
```bash
bin/bos doctor            # 21-point self-check with fix hints
tail -50 analysis/analysis/logs/bos.log     # inspect last daemon log entries
pgrep -a -f uvicorn       # check whether a stale daemon process is alive
```

**Fix:**
```bash
bin/bos daemon stop       # gracefully stop any running instance
bin/bos daemon start      # re-launch
bin/bos health            # confirm API responds on port 7420
```

If `bos daemon stop` itself times out, forcibly terminate the stale uvicorn process:
```bash
pkill -f 'uvicorn bos_daemon'
bin/bos daemon start
```
### Troubleshoot 3 — Import errors after fresh clone (`ModuleNotFoundError`)

**Symptom:**

```
ModuleNotFoundError: No module named 'organs'
ModuleNotFoundError: No module named 'fastapi'
```

**Diagnosis:** The package is not installed in development mode, or the Z-Spore symlinks are broken.
```bash
pip show bos-nucleus 2>&1 | head -5    # check editable install
ls -la nucleus/Z_*                     # verify Z-Spore symlinks exist
python3 -c "import organs; print(organs.__file__)"
```

**Fix:**
```bash
pip install -e .                        # installs package in editable mode
pip install -r requirements/core.txt   # ensure all dependencies present
source .venv/bin/activate              # activate venv if not already active
bin/bos doctor                         # re-run 21-point check
```

If symlinks under `nucleus/Z_*` are broken or missing, re-run init:
```bash
bin/bos init
```
### Troubleshoot 5 — Tests failing after code changes

**Symptom:** `pytest` exits non-zero with failures in `tests/unit/`:

```
FAILED tests/unit/nucleus/test_layer_enforcement.py::test_cross_layer_import
ImportError: nucleus layer violation — direct organ import not allowed
```

**Diagnosis:**
```bash
pytest tests/unit/nucleus/test_layer_enforcement.py -v   # isolate layer violations
pytest tests/ -x --tb=short                              # stop on first failure, compact trace
grep -rn 'sys.path.insert' nucleus/ organs/              # detect forbidden path mutations
```

**Fix:**
- Never add `sys.path.insert(...)` outside the `Z-Spore` bootstrap file.
- Use underscore-aliased imports where the layer enforcer requires them:
  ```python
  # correct — alias-gated import
  from nucleus.Z_Microkernel import _some_module as _some_module
  # wrong — direct cross-layer import
  from organs.D_Memory import core
  ```
- Re-install in editable mode if test collection itself fails:
  ```bash
  pip install -e .
  pytest tests/unit/ -v
  ```
*Happy building. The mesh is waiting for your workers.*

## 🗺️ 位置与职责

本页是 `docs/01-users/01-getting-started/` 下的 quickstart 叶子节点，负责 5 分钟内跑通最短路径。  
它比根级 `QUICKSTART.md` 更贴近 docs 路由，但比 `03-first-task.md` 更短。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/01-users/01-getting-started/02-quick-start.md` | docs quickstart | 需要 docs 内 canonical 入口时 |
| `docs/01-users/01-getting-started/03-first-task.md` | 首任务详细教程 | 需要更完整 task journey 时 |
| `docs/01-users/03-guides/cli-guide.md` | CLI 命令参考 | 需要详细参数与行为时 |

## ✍️ 操作规范

- 只保留最短可执行链路
- 守护 daemon-backed 与 offline 边界
- 命令文案必须与 CLI 输出保持一致

## 🔗 依赖关系

- 依赖于：`QUICKSTART.md`、`bin/bos_cli/help_cmd.py`、`bin/bos_cli/task_cmd.py`
- 被依赖于：`docs/01-users/README.md`、新用户 first-success 路径

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/01-users/01-getting-started/02-quick-start.md
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- 根 quickstart：`QUICKSTART.md`
- 首任务教程：`03-first-task.md`
- CLI Guide：`../03-guides/cli-guide.md`

## 🔄 如何更新本文件

- first-success 路径变更时同步更新代码块
- 修改后运行本页验证命令
