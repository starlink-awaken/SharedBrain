#!/usr/bin/env python3
import os
import sqlite3

db_path = os.path.expanduser('~/.bos-mcp/messages.db')
os.makedirs(os.path.dirname(db_path), exist_ok=True)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create the nodes table for the public registry
cursor.execute('''
    CREATE TABLE IF NOT EXISTS nodes (
        id TEXT PRIMARY KEY,
        role TEXT,
        node_type TEXT, -- 'passive' or 'active'
        status TEXT, -- 'online', 'busy', 'offline'
        last_heartbeat REAL
    )
''')
conn.commit()
print("Nodes table created successfully in messages.db.")
conn.close()
