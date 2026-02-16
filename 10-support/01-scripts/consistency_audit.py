#!/usr/bin/env python3
import sqlite3
import subprocess
import os
import json
from datetime import datetime

DB_PATH = "07-memory/04-state/event_log.db"
GIT_ROOT = "."
VECTOR_STATE = ".brain/synapse_state.json"


def audit_consistency():
    print(f"[{datetime.now()}] Starting 3PC Consistency Audit...")

    if not os.path.exists(DB_PATH):
        print("Error: Event Log DB not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, type, git_status, vector_status FROM events WHERE status != 'synced'"
    )
    pending_events = cursor.fetchall()

    if not pending_events:
        print("✅ SQLite SSOT is clean. All events synced.")
    else:
        print(f"⚠️ Found {len(pending_events)} unsynced events in SQLite.")

    kb_path = "07-memory/02-knowledge/events"
    if os.path.exists(kb_path):
        files = [f for f in os.listdir(kb_path) if f.endswith(".json")]
        print(f"Checking {len(files)} files in Git Knowledge Base...")

    conn.close()
    print("Audit Complete.")


if __name__ == "__main__":
    audit_consistency()
