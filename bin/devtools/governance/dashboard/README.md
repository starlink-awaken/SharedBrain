---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---

# Governance Dashboard

A real-time web interface for monitoring and controlling the SharedBrain B-OS governance platform.

## Features

- **Real-time Scanning**: Run governance scans with multiple scanners
- **Issue Management**: View and fix governance issues
- **Audit Log**: Track all governance actions for compliance
- **Policy Management**: View and manage governance policies
- **WebSocket Updates**: Live updates for scan and fix operations
- **Responsive Design**: Works on desktop and mobile devices

## Quick Start

### Start the Dashboard

```bash
# Option 1: Run directly
python3 bin/devtools/governance/dashboard/server.py

# Option 2: Use uvicorn with hot reload
uvicorn bin.devtools.governance.dashboard.server:app --reload --port 7421
```

### Access the Dashboard

Open your browser and navigate to:

```
http://localhost:7421
```

## API Endpoints

### Scanning

- `GET /api/scans` - List all available scanners
- `POST /api/scan` - Run a governance scan

  ```json
  {
    "scanners": ["metadata_scanner", "code_quality_scanner"],
    "paths": ["."],
    "dry_run": true,
    "auto_fix": false
  }
  ```

### Fixing

- `POST /api/fix` - Fix specified issues

  ```json
  {
    "issue_ids": ["issue-1", "issue-2"],
    "dry_run": true,
    "auto_fix": false
  }
  ```

### Audit

- `GET /api/audit/records` - Get audit records

  Query parameters:
  - `action_type`: Filter by action type (scan, fix)
  - `auditor`: Filter by auditor name
  - `compliance`: Filter by compliance status (true/false)

### Policies

- `GET /api/policies` - Get all governance policies

### Health

- `GET /health` - Health check endpoint

### WebSocket

- `WS /ws` - WebSocket endpoint for real-time updates

  Message types:
  - `scan_complete`: Scan operation completed
  - `fix_complete`: Fix operation completed

## Dashboard Panels

### Scans Panel

- Select scanners to run
- Configure scan paths
- Toggle dry-run mode
- Toggle auto-fix (requires approval)
- View recent scan history

### Issues Panel

- View all found issues
- Filter by severity (critical, high, medium, low)
- Select multiple issues
- Fix selected issues in batch

### Audit Log Panel

- View all governance actions
- Filter by action type, auditor, compliance
- Track who did what and when

### Policies Panel

- View all governance policies
- See policy settings (auto-fix, approval requirements)
- Monitor policy compliance

## Architecture

```
dashboard/
├── server.py              # FastAPI application
├── templates/
│   └── index.html        # Main dashboard UI
├── static/
│   ├── css/
│   │   └── dashboard.css # Dashboard styles
│   └── js/
│       └── dashboard.js   # Dashboard logic
└── test_server.py        # Test script
```

## Components

### FastAPI Server (`server.py`)

- Provides REST API for governance operations
- WebSocket connection manager for real-time updates
- Integrates with GovernanceOrchestrator for operations
- Uses ActionAuditor and PolicyAuditor for compliance tracking

### Frontend

**HTML Template (`templates/index.html`)**:
- Bootstrap-based responsive layout
- Four main panels: Scans, Issues, Audit Log, Policies
- Stats cards for issue counts

**CSS (`static/css/dashboard.css`)**:
- Custom styles for issue cards
- Severity-based color coding
- Responsive design for mobile devices

**JavaScript (`static/js/dashboard.js`)**:
- WebSocket client for real-time updates
- REST API client for governance operations
- Interactive UI for scanning and fixing issues

## Data Flow

1. User runs scan via dashboard
2. Frontend sends POST request to `/api/scan`
3. Server calls orchestrator.run_scan()
4. Orchestrator runs selected scanners
5. Results returned to frontend
6. WebSocket broadcast to all connected clients
7. Frontend updates UI with results

## Security Considerations

- Dry-run mode is enabled by default
- Auto-fix requires explicit approval
- All actions are logged in audit trail
- Policy enforcement prevents dangerous operations

## Development

### Run Tests

```bash
python3 bin/devtools/governance/dashboard/test_server.py
```

### Add New Features

1. Add API endpoint in `server.py`
2. Add UI component in `templates/index.html`
3. Add client logic in `static/js/dashboard.js`
4. Add styles in `static/css/dashboard.css`

### Monitor Logs

```bash
# Run with debug logging
uvicorn bin.devtools.governance.dashboard.server:app --reload --log-level debug
```

## Troubleshooting

### Server won't start

- Check port 7421 is available
- Verify all dependencies are installed: `pip install fastapi uvicorn jinja2`
- Check PYTHONPATH includes repository root

### WebSocket disconnected

- Check firewall settings
- Verify browser supports WebSockets
- Check server logs for errors

### Issues not displaying

- Check browser console for errors
- Verify scan completed successfully
- Check API response format

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Scheduled scans and reports
- [ ] Policy editor (create/edit/delete policies)
- [ ] Issue history and trends
- [ ] Export audit logs (CSV, JSON)
- [ ] Dark mode theme
- [ ] Mobile app version
- [ ] Integration with CI/CD pipelines

## See Also

- [Governance Platform Documentation](../../../docs/plans/)
- [Orchestrator](../orchestrator.py)
- [Scanners](../scanners/)
- [Fixers](../fixers/)
- [Auditors](../auditors/)
