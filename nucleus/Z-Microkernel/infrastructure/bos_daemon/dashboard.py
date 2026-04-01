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

import sqlite3
import time
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

# 数据库路径
DB_REGISTRY = Path("data/db/core/registry.db")
DB_TASKS = Path("data/db/organs/execution/tasks.db")
DB_SYNAPSE = Path("data/db/core/synapse_registry.db")


def _get_db_stats() -> dict:
    """获取数据库统计"""
    stats = {
        "workers": {"online": 0, "offline": 0, "total": 0},
        "tasks": {"pending": 0, "dispatched": 0, "completed": 0, "failed": 0},
        "visions": {"total": 0, "pending": 0, "decomposed": 0},
        "uptime": 0,
    }

    # Workers 统计
    try:
        if DB_REGISTRY.exists():
            with sqlite3.connect(DB_REGISTRY) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT status, COUNT(*) FROM agents GROUP BY status")
                for row in cursor.fetchall():
                    status, count = row[0], row[1]
                    stats["workers"]["total"] += count
                    if status == "ONLINE":
                        stats["workers"]["online"] = count
                    elif status == "OFFLINE":
                        stats["workers"]["offline"] = count
    except sqlite3.Error:
        pass

    # Tasks 统计
    try:
        if DB_TASKS.exists():
            with sqlite3.connect(DB_TASKS) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
                for row in cursor.fetchall():
                    status, count = row[0], row[1]
                    status_lower = status.lower() if status else "unknown"
                    if status_lower in stats["tasks"]:
                        stats["tasks"][status_lower] = count
    except sqlite3.Error:
        pass

    # Visions 统计
    try:
        if DB_TASKS.exists():
            with sqlite3.connect(DB_TASKS) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT status, COUNT(*) FROM visions GROUP BY status")
                for row in cursor.fetchall():
                    status, count = row[0], row[1]
                    stats["visions"]["total"] += count
                    if status == "PENDING":
                        stats["visions"]["pending"] = count
                    elif status == "DECOMPOSED":
                        stats["visions"]["decomposed"] = count
    except sqlite3.Error:
        pass

    return stats


def _get_workers_list() -> list:
    """获取 Workers 列表"""
    workers = []
    try:
        if DB_REGISTRY.exists():
            conn = sqlite3.connect(f"file:{DB_REGISTRY}?mode=ro", uri=True, timeout=5.0)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT agent_id, persona, capabilities, status, last_seen FROM agents ORDER BY last_seen DESC"
            )
            for row in cursor.fetchall():
                caps = []
                try:
                    import json

                    caps = json.loads(row[2]) if row[2] else []
                except (json.JSONDecodeError, TypeError):
                    caps = [c.strip() for c in (row[2] or "").split(",") if c.strip()]
                workers.append(
                    {
                        "id": row[0],
                        "persona": row[1] or "Unknown",
                        "capabilities": caps,
                        "status": row[3] or "UNKNOWN",
                        "last_heartbeat": row[4] or 0,
                    }
                )
            conn.close()
    except sqlite3.Error:
        pass
    return workers


def _get_tasks_list(limit: int = 50) -> list:
    """获取 Tasks 列表"""
    tasks = []
    try:
        if DB_TASKS.exists():
            conn = sqlite3.connect(f"file:{DB_TASKS}?mode=ro", uri=True, timeout=5.0)
            cursor = conn.cursor()
            # SQL injection prevention: validate limit parameter
            limit = int(limit) if isinstance(limit, (int, str)) and int(limit) > 0 else 20
            cursor.execute(
                "SELECT id, summary, status, assigned_worker, created_at FROM tasks ORDER BY created_at DESC LIMIT ?",
                (limit,)
            )
            for row in cursor.fetchall():
                tasks.append(
                    {
                        "id": row[0] or "",
                        "description": row[1] or "No description",
                        "status": row[2] or "UNKNOWN",
                        "assigned_to": row[3] or "Unassigned",
                        "created_at": row[4] or 0,
                    }
                )
            conn.close()
    except sqlite3.Error:
        pass
    return tasks


def _get_visions_list(limit: int = 20) -> list:
    """获取 Visions 列表"""
    visions = []
    try:
        if DB_TASKS.exists():
            conn = sqlite3.connect(f"file:{DB_TASKS}?mode=ro", uri=True, timeout=5.0)
            cursor = conn.cursor()
            limit = int(limit) if isinstance(limit, (int, str)) and int(limit) > 0 else 20
            cursor.execute(
                "SELECT id, content, status, created_at FROM visions ORDER BY created_at DESC LIMIT ?",
                (limit,)
            )
            for row in cursor.fetchall():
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
            conn.close()
    except sqlite3.Error:
        pass
    return visions


# =============================================================================
# API Endpoints
# =============================================================================


@router.get("/api/stats")
async def get_stats():
    """获取系统统计"""
    return _get_db_stats()


@router.get("/api/workers")
async def get_workers():
    """获取 Workers 列表"""
    return {"workers": _get_workers_list()}


@router.get("/api/tasks")
async def get_tasks(limit: int = 50):
    """获取 Tasks 列表"""
    return {"tasks": _get_tasks_list(limit)}


@router.get("/api/visions")
async def get_visions(limit: int = 20):
    """获取 Visions 列表"""
    return {"visions": _get_visions_list(limit)}


@router.get("/api/health")
async def get_health():
    """健康检查"""
    stats = _get_db_stats()
    return {
        "status": "healthy",
        "workers_online": stats["workers"]["online"],
        "tasks_pending": stats["tasks"]["pending"],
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


@router.get("/", response_class=HTMLResponse)
async def dashboard():
    """Dashboard HTML 页面"""
    return HTMLResponse(content=DASHBOARD_HTML)
