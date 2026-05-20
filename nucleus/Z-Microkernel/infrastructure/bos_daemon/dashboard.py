"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dashboard ≡ Dashboard
# 内涵 ≝ {Dashboard}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Dashboard)}
# 功能 ⊢ {Init_Dashboard, Execute_Dashboard, Validate_Dashboard}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---
# Type: Infrastructure
# Status: ACTIVE
# Layer: L1
# Domain: Nucleus
"""
B-OS Dashboard - 实时监控面板

提供系统状态、Workers、Tasks、Visions 的实时监控能力。
零依赖：纯 HTML/CSS/JS + FastAPI，无需外部框架。
"""

import logging
import sqlite3
import time
from collections.abc import Callable
from pathlib import Path
from typing import TypeAlias, TypedDict, TypeVar, cast

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
_log = logging.getLogger(__name__)

# 数据库路径
DB_REGISTRY = Path("data/db/core/registry.db")
DB_TASKS = Path("data/db/organs/execution/tasks.db")
DB_SYNAPSE = Path("data/db/core/synapse_registry.db")
_SQLITE_TIMEOUT_SECONDS = 5.0


class ReadError(TypedDict):
    source: str
    database: str
    reason: str
    detail: str


class WorkerStats(TypedDict):
    online: int
    offline: int
    total: int


class TaskStats(TypedDict):
    pending: int
    dispatched: int
    completed: int
    failed: int


class VisionStats(TypedDict):
    total: int
    pending: int
    decomposed: int


class StatsPayload(TypedDict):
    workers: WorkerStats
    tasks: TaskStats
    visions: VisionStats
    uptime: int
    status: str
    errors: list[ReadError]


class WorkerPayload(TypedDict):
    id: str
    persona: str
    capabilities: list[str]
    status: str
    last_heartbeat: float


class WorkersResponse(TypedDict):
    status: str
    workers: list[WorkerPayload]
    errors: list[ReadError]


class TaskPayload(TypedDict):
    id: str
    description: str
    status: str
    assigned_to: str
    created_at: float


class TasksResponse(TypedDict):
    status: str
    tasks: list[TaskPayload]
    errors: list[ReadError]


class VisionPayload(TypedDict):
    id: str
    title: str
    status: str
    created_at: float


class VisionsResponse(TypedDict):
    status: str
    visions: list[VisionPayload]
    errors: list[ReadError]


class HealthPayload(TypedDict):
    status: str
    workers_online: int
    tasks_pending: int
    read_status: str
    errors: list[ReadError]
    timestamp: float


StatRow: TypeAlias = tuple[str | None, int]
WorkerRow: TypeAlias = tuple[str | None, str | None, str | None, str | None, float | None]
TaskRow: TypeAlias = tuple[str | None, str | None, str | None, str | None, float | None]
VisionRow: TypeAlias = tuple[str | None, str | None, str | None, float | None]

T = TypeVar("T")
SQLiteReader: TypeAlias = Callable[[sqlite3.Connection], T]


def _read_status(total_sources: int, errors: list[ReadError]) -> str:
    """Classify dashboard read status without hiding partial failures."""
    if not errors:
        return "success"
    if len(errors) < total_sources:
        return "degraded"
    return "error"


def _health_status(read_status: str) -> str:
    """Map dashboard read status to health semantics."""
    if read_status == "success":
        return "healthy"
    if read_status == "degraded":
        return "degraded"
    return "error"


def _build_read_error(source: str, db_path: Path, *, exc: sqlite3.Error | None = None) -> ReadError:
    """Create an explicit dashboard read error payload."""
    if exc is None:
        detail = "database file is missing or unreadable"
        reason = "database_unavailable"
    else:
        detail = str(exc) or exc.__class__.__name__
        reason = "sqlite_read_failed"

    error: ReadError = {
        "source": source,
        "database": str(db_path),
        "reason": reason,
        "detail": detail,
    }
    _log.warning("Dashboard read failure: %s", error)
    return error


def _read_sqlite(db_path: Path, source: str, reader: SQLiteReader[T]) -> tuple[T | None, ReadError | None]:
    """Run a readonly sqlite read and surface failures explicitly."""
    if not db_path.exists():
        return None, _build_read_error(source, db_path)

    try:
        with sqlite3.connect(
            f"file:{db_path}?mode=ro",
            uri=True,
            timeout=_SQLITE_TIMEOUT_SECONDS,
        ) as conn:
            return reader(conn), None
    except sqlite3.Error as exc:
        return None, _build_read_error(source, db_path, exc=exc)


def _get_db_stats() -> StatsPayload:
    """获取数据库统计"""
    stats: StatsPayload = {
        "workers": {"online": 0, "offline": 0, "total": 0},
        "tasks": {"pending": 0, "dispatched": 0, "completed": 0, "failed": 0},
        "visions": {"total": 0, "pending": 0, "decomposed": 0},
        "uptime": 0,
        "status": "success",
        "errors": [],
    }
    errors: list[ReadError] = []

    # Workers 统计
    worker_rows, worker_error = _read_sqlite(
        DB_REGISTRY,
        "workers",
        lambda conn: cast(list[StatRow], conn.execute("SELECT status, COUNT(*) FROM agents GROUP BY status").fetchall()),
    )
    if worker_error:
        errors.append(worker_error)
    else:
        worker_rows = worker_rows or []
        for status, count in worker_rows:
            stats["workers"]["total"] += count
            if status == "ONLINE":
                stats["workers"]["online"] = count
            elif status == "OFFLINE":
                stats["workers"]["offline"] = count

    # Tasks 统计 (使用 task_records 表)
    task_rows, task_error = _read_sqlite(
        DB_TASKS,
        "tasks",
        lambda conn: cast(
            list[StatRow],
            conn.execute(
                """
                SELECT state, COUNT(*)
                FROM task_records
                WHERE task_type IS NULL OR task_type != 'vision'
                GROUP BY state
                """
            ).fetchall(),
        ),
    )
    if task_error:
        errors.append(task_error)
    else:
        task_rows = task_rows or []
        for status, count in task_rows:
            status_lower = status.lower() if status else "unknown"
            if status_lower == "pending":
                stats["tasks"]["pending"] = count
            elif status_lower in ("running", "retrying"):
                stats["tasks"]["dispatched"] = count
            elif status_lower == "completed":
                stats["tasks"]["completed"] = count
            elif status_lower in ("failed", "dead_letter"):
                stats["tasks"]["failed"] = count

    # Visions 统计 (从 task_records 中按 task_type='vision' 筛选)
    vision_rows, vision_error = _read_sqlite(
        DB_TASKS,
        "visions",
        lambda conn: cast(list[StatRow], conn.execute("SELECT state, COUNT(*) FROM task_records WHERE task_type='vision' GROUP BY state").fetchall()),
    )
    if vision_error:
        errors.append(vision_error)
    else:
        vision_rows = vision_rows or []
        for vision_state, count in vision_rows:
            vision_state_lower = vision_state.lower() if vision_state else "unknown"
            stats["visions"]["total"] += count
            if vision_state_lower == "pending":
                stats["visions"]["pending"] = count
            elif vision_state_lower in ("running", "decomposed"):
                stats["visions"]["decomposed"] = count

    stats["errors"] = errors
    stats["status"] = _read_status(total_sources=3, errors=errors)
    return stats


def _get_workers_list() -> WorkersResponse:
    """获取 Workers 列表"""
    def _reader(conn: sqlite3.Connection) -> list[WorkerRow]:
        return cast(
            list[WorkerRow],
            conn.execute(
            "SELECT agent_id, persona, capabilities, status, last_seen FROM agents ORDER BY last_seen DESC"
            ).fetchall(),
        )

    rows, error = _read_sqlite(DB_REGISTRY, "workers", _reader)
    if error:
        return {"status": "error", "workers": [], "errors": [error]}
    rows = rows or []

    workers: list[WorkerPayload] = []
    for row in rows:
        raw_caps = row[2]
        caps: list[str] = []
        try:
            import json

            if raw_caps:
                loaded_caps = json.loads(raw_caps)
                if isinstance(loaded_caps, list):
                    caps = [str(cap) for cap in loaded_caps]
                elif loaded_caps is not None:
                    caps = [str(loaded_caps)]
        except (json.JSONDecodeError, TypeError):
            caps = [c.strip() for c in (raw_caps or "").split(",") if c.strip()]
        workers.append(
            {
                "id": row[0] or "",
                "persona": row[1] or "Unknown",
                "capabilities": caps,
                "status": row[3] or "UNKNOWN",
                "last_heartbeat": row[4] or 0,
            }
        )
    return {"status": "success", "workers": workers, "errors": []}


def _get_tasks_list(limit: int = 50) -> TasksResponse:
    """获取 Tasks 列表"""
    # SQL injection prevention: validate limit parameter
    limit = int(limit) if isinstance(limit, (int, str)) and int(limit) > 0 else 20

    def _reader(conn: sqlite3.Connection) -> list[TaskRow]:
        return cast(
            list[TaskRow],
            conn.execute(
                "SELECT task_id, intent, state, worker_id, created_at FROM task_records ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall(),
        )

    rows, error = _read_sqlite(DB_TASKS, "tasks", _reader)
    if error:
        return {"status": "error", "tasks": [], "errors": [error]}
    rows = rows or []

    tasks: list[TaskPayload] = []
    for row in rows:
        tasks.append(
            {
                "id": row[0] or "",
                "description": row[1] or "No description",
                "status": row[2] or "UNKNOWN",
                "assigned_to": row[3] or "Unassigned",
                "created_at": row[4] or 0,
            }
        )
    return {"status": "success", "tasks": tasks, "errors": []}


def _get_visions_list(limit: int = 20) -> VisionsResponse:
    """获取 Visions 列表"""
    limit = int(limit) if isinstance(limit, (int, str)) and int(limit) > 0 else 20

    def _reader(conn: sqlite3.Connection) -> list[VisionRow]:
        return cast(
            list[VisionRow],
            conn.execute(
                "SELECT task_id, intent, state, created_at FROM task_records WHERE task_type='vision' ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall(),
        )

    rows, error = _read_sqlite(DB_TASKS, "visions", _reader)
    if error:
        return {"status": "error", "visions": [], "errors": [error]}
    rows = rows or []

    visions: list[VisionPayload] = []
    for row in rows:
        content = row[1] or "Untitled"
        # Truncate long content for display
        title = content[:60] + "..." if len(content) > 60 else content
        visions.append(
            {
                "id": row[0] or "",
                "title": title,
                "status": row[2] or "UNKNOWN",
                "created_at": row[3] or 0,
            }
        )
    return {"status": "success", "visions": visions, "errors": []}


# =============================================================================
# API Endpoints
# =============================================================================


@router.get("/api/stats")  # type: ignore[untyped-decorator]
async def get_stats() -> StatsPayload:
    """获取系统统计"""
    return _get_db_stats()


@router.get("/api/workers")  # type: ignore[untyped-decorator]
async def get_workers() -> WorkersResponse:
    """获取 Workers 列表"""
    return _get_workers_list()


@router.get("/api/tasks")  # type: ignore[untyped-decorator]
async def get_tasks(limit: int = 50) -> TasksResponse:
    """获取 Tasks 列表"""
    return _get_tasks_list(limit)


@router.get("/api/visions")  # type: ignore[untyped-decorator]
async def get_visions(limit: int = 20) -> VisionsResponse:
    """获取 Visions 列表"""
    return _get_visions_list(limit)


@router.get("/api/health")  # type: ignore[untyped-decorator]
async def get_health() -> HealthPayload:
    """健康检查"""
    stats = _get_db_stats()
    return {
        "status": _health_status(stats["status"]),
        "workers_online": stats["workers"]["online"],
        "tasks_pending": stats["tasks"]["pending"],
        "read_status": stats["status"],
        "errors": stats["errors"],
        "timestamp": time.time(),
    }


# =============================================================================
# HTML Dashboard
# =============================================================================

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>B-OS Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f1419;
            color: #e7e9ea;
            min-height: 100vh;
        }
        .header {
            background: #1a1f25;
            padding: 16px 24px;
            border-bottom: 1px solid #2f3336;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .header h1 {
            font-size: 24px;
            color: #1d9bf0;
        }
        .refresh-info {
            font-size: 12px;
            color: #71767b;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 24px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }
        .card {
            background: #1a1f25;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #2f3336;
        }
        .card-title {
            font-size: 14px;
            color: #71767b;
            margin-bottom: 8px;
        }
        .card-value {
            font-size: 36px;
            font-weight: bold;
        }
        .card-value.green { color: #00ba7c; }
        .card-value.yellow { color: #f7931a; }
        .card-value.red { color: #f4212e; }
        .card-value.blue { color: #1d9bf0; }
        .section {
            background: #1a1f25;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #2f3336;
            margin-bottom: 24px;
        }
        .section-title {
            font-size: 18px;
            margin-bottom: 16px;
            padding-bottom: 12px;
            border-bottom: 1px solid #2f3336;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            text-align: left;
            padding: 12px;
            border-bottom: 1px solid #2f3336;
        }
        th {
            color: #71767b;
            font-weight: 500;
            font-size: 12px;
            text-transform: uppercase;
        }
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 16px;
            font-size: 12px;
            font-weight: 500;
        }
        .status-online { background: #00ba7c33; color: #00ba7c; }
        .status-offline { background: #f4212e33; color: #f4212e; }
        .status-pending { background: #f7931a33; color: #f7931a; }
        .status-dispatched { background: #1d9bf033; color: #1d9bf0; }
        .status-completed { background: #00ba7c33; color: #00ba7c; }
        .status-failed { background: #f4212e33; color: #f4212e; }
        .caps {
            display: flex;
            flex-wrap: wrap;
            gap: 4px;
        }
        .cap-tag {
            background: #2f3336;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            color: #8b98a5;
        }
        .loading {
            text-align: center;
            padding: 40px;
            color: #71767b;
        }
        .error {
            color: #f4212e;
            padding: 12px;
            background: #f4212e22;
            border-radius: 8px;
            margin: 16px 0;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>B-OS Dashboard</h1>
        <div class="refresh-info">Auto-refresh: 5s | <span id="last-update">-</span></div>
    </div>

    <div class="container">
        <!-- Stats Cards -->
        <div class="grid">
            <div class="card">
                <div class="card-title">Workers Online</div>
                <div class="card-value green" id="workers-online">-</div>
            </div>
            <div class="card">
                <div class="card-title">Tasks Pending</div>
                <div class="card-value yellow" id="tasks-pending">-</div>
            </div>
            <div class="card">
                <div class="card-title">Tasks Dispatched</div>
                <div class="card-value blue" id="tasks-dispatched">-</div>
            </div>
            <div class="card">
                <div class="card-title">Visions Total</div>
                <div class="card-value" id="visions-total">-</div>
            </div>
        </div>

        <!-- Workers Table -->
        <div class="section">
            <h2 class="section-title">Workers</h2>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Persona</th>
                        <th>Capabilities</th>
                        <th>Status</th>
                        <th>Last Heartbeat</th>
                    </tr>
                </thead>
                <tbody id="workers-table">
                    <tr><td colspan="5" class="loading">Loading...</td></tr>
                </tbody>
            </table>
        </div>

        <!-- Tasks Table -->
        <div class="section">
            <h2 class="section-title">Recent Tasks (Last 50)</h2>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Description</th>
                        <th>Status</th>
                        <th>Assigned To</th>
                        <th>Created</th>
                    </tr>
                </thead>
                <tbody id="tasks-table">
                    <tr><td colspan="5" class="loading">Loading...</td></tr>
                </tbody>
            </table>
        </div>

        <!-- Visions Table -->
        <div class="section">
            <h2 class="section-title">Recent Visions</h2>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Title</th>
                        <th>Status</th>
                        <th>Created</th>
                    </tr>
                </thead>
                <tbody id="visions-table">
                    <tr><td colspan="4" class="loading">Loading...</td></tr>
                </tbody>
            </table>
        </div>
    </div>

    <script>
        function formatTime(timestamp) {
            if (!timestamp) return '-';
            const date = new Date(timestamp * 1000);
            return date.toLocaleTimeString() + ' ' + date.toLocaleDateString();
        }

        function timeAgo(timestamp) {
            if (!timestamp) return '-';
            const seconds = Math.floor(Date.now() / 1000 - timestamp);
            if (seconds < 60) return seconds + 's ago';
            if (seconds < 3600) return Math.floor(seconds / 60) + 'm ago';
            if (seconds < 86400) return Math.floor(seconds / 3600) + 'h ago';
            return Math.floor(seconds / 86400) + 'd ago';
        }

        function statusBadge(status) {
            const statusClass = status.toLowerCase();
            return '<span class="status-badge status-' + statusClass + '">' + status + '</span>';
        }

        function capsTags(caps) {
            if (!caps || caps.length === 0) return '-';
            return caps.map(c => '<span class="cap-tag">' + c + '</span>').join('');
        }

        async function fetchData() {
            try {
                // Fetch stats
                const statsRes = await fetch('/dashboard/api/stats');
                const stats = await statsRes.json();
                document.getElementById('workers-online').textContent = stats.workers.online;
                document.getElementById('tasks-pending').textContent = stats.tasks.pending;
                document.getElementById('tasks-dispatched').textContent = stats.tasks.dispatched;
                document.getElementById('visions-total').textContent = stats.visions.total;

                // Fetch workers
                const workersRes = await fetch('/dashboard/api/workers');
                const workersData = await workersRes.json();
                const workersHtml = workersData.workers.map(w =>
                    '<tr>' +
                    '<td>' + w.id + '</td>' +
                    '<td>' + w.persona + '</td>' +
                    '<td><div class="caps">' + capsTags(w.capabilities) + '</div></td>' +
                    '<td>' + statusBadge(w.status) + '</td>' +
                    '<td>' + timeAgo(w.last_heartbeat) + '</td>' +
                    '</tr>'
                ).join('');
                document.getElementById('workers-table').innerHTML = workersHtml || '<tr><td colspan="5" class="loading">No workers</td></tr>';

                // Fetch tasks
                const tasksRes = await fetch('/dashboard/api/tasks?limit=50');
                const tasksData = await tasksRes.json();
                const tasksHtml = tasksData.tasks.map(t =>
                    '<tr>' +
                    '<td>' + t.id.substring(0, 12) + '...</td>' +
                    '<td>' + t.description.substring(0, 60) + (t.description.length > 60 ? '...' : '') + '</td>' +
                    '<td>' + statusBadge(t.status) + '</td>' +
                    '<td>' + t.assigned_to + '</td>' +
                    '<td>' + timeAgo(t.created_at) + '</td>' +
                    '</tr>'
                ).join('');
                document.getElementById('tasks-table').innerHTML = tasksHtml || '<tr><td colspan="5" class="loading">No tasks</td></tr>';

                // Fetch visions
                const visionsRes = await fetch('/dashboard/api/visions?limit=20');
                const visionsData = await visionsRes.json();
                const visionsHtml = visionsData.visions.map(v =>
                    '<tr>' +
                    '<td>' + v.id.substring(0, 12) + '...</td>' +
                    '<td>' + v.title + '</td>' +
                    '<td>' + statusBadge(v.status) + '</td>' +
                    '<td>' + timeAgo(v.created_at) + '</td>' +
                    '</tr>'
                ).join('');
                document.getElementById('visions-table').innerHTML = visionsHtml || '<tr><td colspan="4" class="loading">No visions</td></tr>';

                // Update timestamp
                document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
            } catch (err) {
                console.error('Fetch error:', err);
            }
        }

        // Initial fetch
        fetchData();

        // Auto-refresh every 5 seconds
        setInterval(fetchData, 5000);
    </script>
</body>
</html>
"""


@router.get("/", response_class=HTMLResponse)  # type: ignore[untyped-decorator]
async def dashboard() -> HTMLResponse:
    """Dashboard HTML 页面"""
    return HTMLResponse(content=DASHBOARD_HTML)
