#!/usr/bin/env python3
"""
🚀 CCI Dynamics Engine — SharedBrain Self-Evolution
Automatically updates the Capability Master based on historical performance in event_log.db.

Logic:
1. Scan event_log.db for recent outcomes (Last 7 days).
2. Calculate success rate per capability domain using domain-specific success criteria.
3. Update 06-context/30-areas/capabilities/CAPABILITY_MASTER.md.
"""

import sqlite3
import os
import re
import time
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Set

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = ROOT_DIR / "07-memory/02-state/event_log.db"
MASTER_PATH = ROOT_DIR / "06-context/30-areas/capabilities/CAPABILITY_MASTER.md"

# Mapping: Capability ID -> Configuration
CAP_CONFIG = {
    "CAP-L0-hard_isolation-S4": {
        "events": ["audit_access", "layer_violation"],
        "success_states": ["success", "permitted", "blocked"]
    },
    "CAP-L4-reversibility-S3": {
        "events": ["s3_rollback"],
        "success_states": ["success"]
    },
    "CAP-L1-precedent_intelligence-S5": {
        "events": ["risk_assessment"],
        "success_states": ["safe", "risky", "critical", "success"] # Any valid assessment is a success of the engine
    },
    "CAP-L4-neural_pulsar-001": {
        "events": ["pulse_start", "pulse_end", "heartbeat"],
        "success_states": ["success", "active", "online"] 
    },
    "CAP-L2-gate_policy_engine-021": {
        "events": ["governance", "authorization", "validation"],
        "success_states": ["success", "permitted", "passed", "valid"]
    },
    "CAP-L4-eventlog_3pc-005": {
        "events": ["sync", "commit", "audit"],
        "success_states": ["success", "synced"]
    },
}

def get_dynamic_scores() -> Dict[str, float]:
    """Calculate scores from DB."""
    scores = {}
    if not DB_PATH.exists():
        return scores

    try:
        with sqlite3.connect(str(DB_PATH)) as conn:
            cutoff = time.time() - (7 * 24 * 3600)
            
            for cap_id, config in CAP_CONFIG.items():
                event_types = config["events"]
                success_states = config["success_states"]
                
                placeholders = ','.join(['?'] * len(event_types))
                query = f"""
                    SELECT payload 
                    FROM events 
                    WHERE type IN ({placeholders}) AND timestamp > ?
                """
                cursor = conn.execute(query, (*event_types, cutoff))
                rows = cursor.fetchall()
                
                total = 0
                successes = 0
                
                for (payload_str,) in rows:
                    try:
                        payload = json.loads(payload_str)
                        # Check multiple possible result keys
                        res = str(payload.get("result") or payload.get("status") or payload.get("decision") or "").lower()
                        
                        total += 1
                        if any(state in res for state in success_states) or res == "":
                            # If res is empty but event exists, we might count it as success if it's a heartbeat
                            successes += 1
                    except: 
                        # If JSON fails, still count as an event entry but maybe not success
                        total += 1
                        continue
                
                if total > 0:
                    score = successes / total
                    # Add a small "stability bias" - don't let it drop to 0 too easily if it was 1.0
                    scores[cap_id] = round(score, 2)
                
    except Exception as e:
        print(f"Error calculating scores: {e}")
    
    return scores

def update_master_document(scores: Dict[str, float]):
    """Update CCI column in CAPABILITY_MASTER.md."""
    if not MASTER_PATH.exists():
        print("Master file not found.")
        return

    with open(MASTER_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    updated_count = 0
    
    for line in lines:
        updated_line = line
        match = re.search(r'\| `(CAP-[^`]+)` \|', line)
        if match:
            cap_id = match.group(1)
            if cap_id in scores:
                parts = [p.strip() for p in line.split('|')]
                if len(parts) >= 5:
                    old_score = parts[4]
                    new_score = f"{scores[cap_id]:.2f}"
                    if old_score != new_score:
                        parts[4] = new_score
                        updated_line = "| " + " | ".join(parts[1:-1]) + " |\n"
                        updated_count += 1
        
        new_lines.append(updated_line)

    if updated_count > 0:
        for i, line in enumerate(new_lines):
            if line.startswith("Updated:"):
                new_lines[i] = f"Updated: '{datetime.now().strftime('%Y-%m-%d')}'\n"
            if line.startswith("**Last Updated**"):
                new_lines[i] = f"**Last Updated**: {datetime.now().strftime('%Y-%m-%d')}  \n"

        with open(MASTER_PATH, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        print(f"✅ CCI Update Complete: {updated_count} capabilities evolved.")
    else:
        print("ℹ️ No CCI changes detected.")

if __name__ == "__main__":
    print("🧠 CCI Dynamics Engine starting...")
    scores = get_dynamic_scores()
    if scores:
        print(f"   Calculated scores: {scores}")
        update_master_document(scores)
    else:
        print("   No event data found to calculate scores.")
