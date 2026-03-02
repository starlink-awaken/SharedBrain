#!/usr/bin/env python3

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import sqlite3

DB_PATH = os.path.expanduser("~/.bos-mcp/messages.db")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Try to add new columns to existing messages table
try:
    cursor.execute("ALTER TABLE messages ADD COLUMN budget REAL DEFAULT 100.0")
    cursor.execute("ALTER TABLE messages ADD COLUMN energy_consumed REAL DEFAULT 0.0")
    cursor.execute("ALTER TABLE messages ADD COLUMN roi_score REAL DEFAULT 0.0")
    print("Added D-Economy columns to 'messages' table.")
except sqlite3.OperationalError as e:
    print(f"Columns might already exist: {e}")

# Try to add economy tracking to nodes table
try:
    cursor.execute("ALTER TABLE nodes ADD COLUMN lifetime_energy REAL DEFAULT 0.0")
    cursor.execute("ALTER TABLE nodes ADD COLUMN average_roi REAL DEFAULT 0.0")
    print("Added D-Economy columns to 'nodes' table.")
except sqlite3.OperationalError as e:
    print(f"Columns might already exist: {e}")

conn.commit()
conn.close()
