#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L4-Interface
Summary: Governance Dashboard - Simple server for testing
Tags:
- governance
- dashboard
- test
---
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add parent directories to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

# Test imports
print("Testing dashboard server imports...")

from bin.devtools.governance import Issue, ScanContext
from bin.devtools.governance.orchestrator import GovernanceOrchestrator, ScanResult
from bin.devtools.governance.auditors import AuditFilters
from bin.devtools.governance.auditors.action_auditor import ActionAuditor
from bin.devtools.governance.auditors.policy_auditor import PolicyAuditor

print("✓ All imports successful")

# Test FastAPI app
print("\nInitializing FastAPI app...")
from bin.devtools.governance.dashboard.server import app

print("✓ FastAPI app created")
print(f"  Title: {app.title}")
print(f"  Version: {app.version}")
print(f"  Routes: {len(app.routes)}")

# Check routes
print("\nAvailable routes:")
for route in app.routes:
    if hasattr(route, 'path') and hasattr(route, 'methods'):
        methods = ', '.join(route.methods) if route.methods else 'N/A'
        print(f"  {methods:10} {route.path}")

print("\n✓ Dashboard server ready!")
print(f"\nTo start the server, run:")
print(f"  python3 bin/devtools/governance/dashboard/server.py")
print(f"\nOr use uvicorn:")
print(f"  uvicorn bin.devtools.governance.dashboard.server:app --reload --port 7421")
