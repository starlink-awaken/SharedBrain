#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L4-Interface
Constraint: "[!!] Dashboard interface - modification requires UX review"
Summary: Governance Dashboard FastAPI server for real-time monitoring
Tags:
- governance
- dashboard
- fastapi
- websocket
- realtime
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Server ≡ Server
# 内涵 ≝ {Server}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Server)}
# 功能 ⊢ {Init_Server, Execute_Server, Validate_Server}
# =============================================================================


from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Add parent directories to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from bin.devtools.governance import ScanContext
from bin.devtools.governance.auditors import AuditFilters
from bin.devtools.governance.auditors.action_auditor import ActionAuditor
from bin.devtools.governance.auditors.policy_auditor import PolicyAuditor
from bin.devtools.governance.orchestrator import GovernanceOrchestrator

# Create FastAPI app
app = FastAPI(
    title="Governance Dashboard",
    description="Real-time governance monitoring and control dashboard",
    version="1.0.0",
)

# Initialize components
orchestrator = GovernanceOrchestrator()
action_auditor = ActionAuditor()
policy_auditor = PolicyAuditor()

# Setup templates and static files
templates_dir = Path(__file__).parent / "templates"
static_dir = Path(__file__).parent / "static"
templates_dir.mkdir(parents=True, exist_ok=True)
static_dir.mkdir(parents=True, exist_ok=True)

templates = Jinja2Templates(directory=str(templates_dir))
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# WebSocket connection manager
class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept a WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict[str, Any]):
        """Broadcast a message to all connected clients."""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:  # noqa: BLE001
                # Connection might be closed
                pass


manager = ConnectionManager()


# Routes
@app.get("/", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    """Render the main dashboard page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/scans", response_class=JSONResponse)
async def list_scans():
    """List all available scanners."""
    scanners = [s.get_name() for s in orchestrator.scanners]
    return {"scanners": scanners}


@app.post("/api/scan", response_class=JSONResponse)
async def run_scan(scan_data: dict[str, Any]):
    """Run a scan with specified parameters."""
    scanner_names = scan_data.get("scanners", [])
    paths = scan_data.get("paths", ["."])
    dry_run = scan_data.get("dry_run", True)
    scan_data.get("auto_fix", False)

    # Create scan context
    context = ScanContext(
        repo_root=str(Path.cwd()),
        branch="main",
        commit="latest",
        dry_run=dry_run,
    )

    # Select scanners
    scanners_to_run = []
    for scanner in orchestrator.scanners:
        if scanner_names and scanner.get_name() not in scanner_names:
            continue
        scanners_to_run.append(scanner)

    # Run scan
    scan_result = await orchestrator.run_scan(scanners_to_run, paths, context)

    # Convert to dict
    result = {
        "scan_id": scan_result.scan_id,
        "duration_ms": scan_result.duration_ms,
        "issues_found": len(scan_result.issues),
        "issues": [
            {
                "id": issue.id,
                "scanner": issue.scanner,
                "type": issue.type,
                "severity": issue.severity,
                "file_path": issue.file_path,
                "line_number": issue.line_number,
                "description": issue.description,
                "suggestion": issue.suggestion,
            }
            for issue in scan_result.issues
        ],
    }

    # Broadcast to connected clients
    await manager.broadcast({"type": "scan_complete", "data": result})

    return result


@app.post("/api/fix", response_class=JSONResponse)
async def fix_issues(fix_data: dict[str, Any]):
    """Fix specified issues."""
    issue_ids = fix_data.get("issue_ids", [])
    dry_run = fix_data.get("dry_run", True)
    auto_fix = fix_data.get("auto_fix", False)

    # Load issues from scan results (simplified - in production, use database)
    issues = []
    for _issue_id in issue_ids:
        # In production, load from database
        # For now, return error
        pass

    # Run fix
    fix_result = await orchestrator.fix_issues(issues, dry_run=dry_run, auto_fix=auto_fix)

    # Convert to dict
    result = {
        "action_id": fix_result.action_id,
        "issues_fixed": fix_result.issues_fixed,
        "issues_failed": fix_result.issues_failed,
        "fixes_applied": [
            {
                "issue_id": fr.issue_id,
                "success": fr.success,
                "changes_made": fr.changes_made,
                "error": fr.error,
            }
            for fr in fix_result.fixes_applied
        ],
    }

    # Broadcast to connected clients
    await manager.broadcast({"type": "fix_complete", "data": result})

    return result


@app.get("/api/audit/records", response_class=JSONResponse)
async def get_audit_records(
    action_type: str | None = None,
    auditor: str | None = None,
    compliance: bool | None = None,
):
    """Get audit records with optional filters."""
    filters = AuditFilters(
        action_type=action_type,
        auditor=auditor,
        compliance=compliance,
    )
    records = action_auditor.query(filters)

    return {
        "records": [
            {
                "id": r.id,
                "action_id": r.action_id,
                "auditor": r.auditor,
                "action_type": r.action_type,
                "compliance": r.compliance,
                "violations": r.violations,
                "audited_at": r.audited_at.isoformat(),
                "notes": r.notes,
            }
            for r in records
        ]
    }


@app.get("/api/policies", response_class=JSONResponse)
async def get_policies():
    """Get all governance policies."""
    # Load policies from policy_auditor
    policies = {}
    for name, policy in policy_auditor.policies.items():
        policies[name] = {
            "id": policy.id,
            "name": policy.name,
            "description": policy.description,
            "scanner": policy.scanner,
            "severity_threshold": policy.severity_threshold,
            "auto_fix_enabled": policy.auto_fix_enabled,
            "requires_approval": policy.requires_approval,
            "created_at": policy.created_at.isoformat(),
        }

    return {"policies": policies}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=7421, log_level="info")
