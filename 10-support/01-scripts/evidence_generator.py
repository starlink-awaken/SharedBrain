#!/usr/bin/env python3
"""
🧬 Evidence Generator — SharedBrain S2 Implementation
Automatically creates verifiable evidence bundles from test results and system audits.
"""

import os
import sys
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
EVIDENCE_DIR = ROOT_DIR / "07-memory/10-evidence"

def generate_evidence(
    capability_id: str,
    collector: str,
    evidence_type: str,
    value: float,
    detail: str,
    intent_id: Optional[str] = None,
    gate_level: str = "G0"
) -> str:
    """
    Creates or updates a verifiable evidence bundle for a capability.
    """
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    
    evidence_file = EVIDENCE_DIR / f"evidence-{capability_id}.json"
    
    # Load existing or create new
    if evidence_file.exists():
        try:
            with open(evidence_file, 'r') as f:
                bundle = json.load(f)
        except:
            bundle = {}
    else:
        bundle = {
            "gate_id": f"{gate_level}-{capability_id[:8]}-{int(time.time())}",
            "gate_level": gate_level,
            "intent_id": intent_id or f"INT-{datetime.now().strftime('%Y%m%d')}-001",
            "capability_id": capability_id,
            "collector": collector,
            "collected_at": time.time(),
            "evidence_items": []
        }

    # Add new item
    item = {
        "source": "auto",
        "owner": "@Governor",
        "type": evidence_type,
        "value": value,
        "detail": detail,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    # Check for duplicate types and update if newer
    updated = False
    for i, existing in enumerate(bundle["evidence_items"]):
        if existing["type"] == evidence_type:
            bundle["evidence_items"][i] = item
            updated = True
            break
    
    if not updated:
        bundle["evidence_items"].append(item)
    
    # Update global metadata
    bundle["collected_at"] = time.time()
    bundle["collector"] = collector
    
    # Write to disk
    with open(evidence_file, 'w', encoding='utf-8') as f:
        json.dump(bundle, f, indent=2, ensure_ascii=False)
    
    # Log to Bus if daemon is likely running
    try:
        import socket
        msg = {
            "type": "EVIDENCE_COLLECTED",
            "source": collector,
            "target": "governance/evidence",
            "payload": {
                "capability_id": capability_id,
                "evidence_type": evidence_type,
                "value": value
            }
        }
        with socket.create_connection(('localhost', 8001), timeout=0.1) as sock:
            sock.sendall(json.dumps(msg).encode())
    except: pass

    return str(evidence_file)

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python3 evidence-generator.py <cap_id> <collector> <type> <value> <detail>")
        sys.exit(1)
    
    path = generate_evidence(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), " ".join(sys.argv[5:]))
    print(f"✅ Evidence generated: {path}")
