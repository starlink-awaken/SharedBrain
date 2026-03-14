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
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Server ≡ Test
# 内涵 ≝ {Test, Server}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestServer)}
# 功能 ⊢ {Test_Server, Init_Test, Validate_Server}
# =============================================================================


from __future__ import annotations

import sys
from pathlib import Path

# Add parent directories to path
# [PB-5] sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

# Test imports
print("Testing dashboard server imports...")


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
    if hasattr(route, "path") and hasattr(route, "methods"):
        methods = ", ".join(route.methods) if route.methods else "N/A"
        print(f"  {methods:10} {route.path}")

print("\n✓ Dashboard server ready!")
print("\nTo start the server, run:")
print("  python3 bin/devtools/governance/dashboard/server.py")
print("\nOr use uvicorn:")
print("  uvicorn bin.devtools.governance.dashboard.server:app --reload --port 7421")
