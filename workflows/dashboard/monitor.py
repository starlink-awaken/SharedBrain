# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""Pipeline monitor — FastAPI dashboard with REST + WebSocket real-time status."""
from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")
RESULT_PATH = PROJECT_ROOT / "data" / "planning_results" / "last_result.json"

app = FastAPI(title="SharedBrain Monitor", version="2.0")


# ── WebSocket connection manager ──

class ConnectionManager:
    def __init__(self):
        self._connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self._connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self._connections:
            self._connections.remove(ws)

    async def broadcast(self, data: dict):
        dead = []
        for ws in self._connections:
            try:
                await ws.send_json(data)
            except (WebSocketDisconnect, RuntimeError):
                dead.append(ws)
        for ws in dead:
            self._connections.remove(ws)


manager = ConnectionManager()


# ── Data helpers ──

def _query_factgraph(sql: str, params: tuple = ()) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()


def _get_counts() -> dict:
    total = _query_factgraph("SELECT COUNT(*) AS n FROM fact_triples")[0]["n"]
    high_conf = _query_factgraph(
        "SELECT COUNT(*) AS n FROM fact_triples WHERE json_extract(metadata, '$.confidence') > 0.7"
    )[0]["n"]
    resolved = _query_factgraph(
        "SELECT COUNT(*) AS n FROM fact_triples WHERE json_extract(metadata, '$.council_weight') IS NOT NULL"
    )[0]["n"]
    entities = _query_factgraph(
        "SELECT COUNT(DISTINCT sub) AS n FROM fact_triples"
    )[0]["n"]
    return {
        "total_facts": total,
        "high_confidence": high_conf,
        "resolved_conflicts": resolved,
        "entities": entities,
    }


def _get_last_pipeline() -> dict:
    if RESULT_PATH.exists():
        try:
            return json.loads(RESULT_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
    return {}


def _get_recent_facts(limit: int = 10) -> list[dict]:
    return _query_factgraph(
        "SELECT sub, pred, obj, source_node_id, timestamp FROM fact_triples ORDER BY timestamp DESC LIMIT ?",
        (limit,),
    )


# ── REST endpoints ──

@app.get("/api/status")
async def api_status():
    return {
        "counts": _get_counts(),
        "last_pipeline": _get_last_pipeline(),
        "timestamp": datetime.now(UTC).isoformat(),
    }


@app.get("/api/facts")
async def api_facts(limit: int = 10):
    return {"facts": _get_recent_facts(limit)}


@app.get("/api/pipeline")
async def api_pipeline():
    result = _get_last_pipeline()
    return {
        "goal": result.get("goal", ""),
        "steps": result.get("steps_executed", []),
        "results": result.get("results", {}),
        "all_passed": result.get("all_passed", False),
        "completed_at": result.get("completed_at", ""),
    }


# ── WebSocket ──

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            data = await ws.receive_text()
            if data == "ping":
                await ws.send_json({
                    "type": "pong",
                    "counts": _get_counts(),
                    "timestamp": datetime.now(UTC).isoformat(),
                })
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        manager.disconnect(ws)


async def broadcast_pipeline_event(event: str, detail: dict = None):
    await manager.broadcast({
        "type": "pipeline_event",
        "event": event,
        "detail": detail or {},
        "timestamp": datetime.now(UTC).isoformat(),
    })


# ── HTML dashboard ──

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SharedBrain Monitor</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', monospace; background: #0d1117; color: #c9d1d9; padding: 20px; }
  h1 { color: #58a6ff; margin-bottom: 20px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 24px; }
  .card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px; }
  .card h3 { color: #8b949e; font-size: 12px; text-transform: uppercase; margin-bottom: 8px; }
  .card .value { font-size: 28px; font-weight: bold; color: #58a6ff; }
  .card .value.green { color: #3fb950; }
  .card .value.yellow { color: #d29922; }
  .pipeline { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px; margin-bottom: 24px; }
  .pipeline h3 { color: #8b949e; margin-bottom: 12px; }
  .step { display: inline-block; padding: 6px 12px; margin: 4px; border-radius: 4px; font-size: 13px; }
  .step.pass { background: #1a3a2a; color: #3fb950; border: 1px solid #3fb950; }
  .step.fail { background: #3a1a1a; color: #f85149; border: 1px solid #f85149; }
  .step.pending { background: #1a1a2e; color: #8b949e; border: 1px solid #30363d; }
  #log { background: #0d1117; border: 1px solid #30363d; border-radius: 8px; padding: 12px; max-height: 300px; overflow-y: auto; font-size: 12px; }
  .log-line { padding: 2px 0; border-bottom: 1px solid #161b22; }
  .log-line .ts { color: #484f58; margin-right: 8px; }
  .log-line .evt { color: #58a6ff; }
  #status { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 8px; }
  #status.online { background: #3fb950; }
  #status.offline { background: #f85149; }
</style>
</head>
<body>
<h1><span id="status" class="online"></span> SharedBrain Monitor</h1>

<div class="grid">
  <div class="card"><h3>总事实数</h3><div class="value" id="total">—</div></div>
  <div class="card"><h3>高置信度</h3><div class="value green" id="highconf">—</div></div>
  <div class="card"><h3>已解决冲突</h3><div class="value yellow" id="resolved">—</div></div>
  <div class="card"><h3>实体数</h3><div class="value" id="entities">—</div></div>
</div>

<div class="pipeline">
  <h3>最近管线</h3>
  <div id="pipeline-goal" style="margin-bottom:8px;color:#8b949e;"></div>
  <div id="pipeline-steps"></div>
</div>

<div class="card" style="margin-bottom:24px;">
  <h3>实时事件日志</h3>
  <div id="log"><div class="log-line"><span class="ts">—</span>等待连接...</div></div>
</div>

<script>
const ws = new WebSocket(`ws://${location.host}/ws`);
const log = document.getElementById('log');
const status = document.getElementById('status');

function addLog(evt, detail) {
  const now = new Date().toISOString().slice(11, 19);
  const line = document.createElement('div');
  line.className = 'log-line';
  line.innerHTML = `<span class="ts">${now}</span> <span class="evt">${evt}</span> ${detail || ''}`;
  log.prepend(line);
  if (log.children.length > 50) log.lastChild.remove();
}

ws.onopen = () => { status.className = 'online'; addLog('connected', 'WebSocket'); };
ws.onclose = () => { status.className = 'offline'; addLog('disconnected', 'WebSocket'); };
ws.onmessage = (e) => {
  const data = JSON.parse(e.data);
  if (data.type === 'pong') {
    updateCounts(data.counts);
  } else if (data.type === 'pipeline_event') {
    addLog(data.event, JSON.stringify(data.detail).slice(0, 80));
  }
};

function updateCounts(c) {
  document.getElementById('total').textContent = c.total_facts;
  document.getElementById('highconf').textContent = c.high_confidence;
  document.getElementById('resolved').textContent = c.resolved_conflicts;
  document.getElementById('entities').textContent = c.entities;
}

async function refresh() {
  try {
    const r = await fetch('/api/status');
    const d = await r.json();
    updateCounts(d.counts);
    if (d.last_pipeline && d.last_pipeline.goal) {
      document.getElementById('pipeline-goal').textContent = '目标: ' + d.last_pipeline.goal;
      const steps = document.getElementById('pipeline-steps');
      steps.innerHTML = '';
      for (const [name, ok] of Object.entries(d.last_pipeline.results || {})) {
        const s = document.createElement('span');
        s.className = 'step ' + (ok ? 'pass' : 'fail');
        s.textContent = name;
        steps.appendChild(s);
      }
    }
  } catch (err) { addLog('error', err.message); }
}

refresh();
setInterval(refresh, 5000);
setInterval(() => ws.send('ping'), 10000);
</script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def dashboard_ui():
    return DASHBOARD_HTML


def start(host: str = "0.0.0.0", port: int = 7421):
    import uvicorn
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    start()
