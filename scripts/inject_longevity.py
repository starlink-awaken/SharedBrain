import os
import sqlite3
import time

db_path = "data/db/organs/memory/fact_graph.db"
os.makedirs(os.path.dirname(db_path), exist_ok=True)

conn = sqlite3.connect(db_path)
conn.execute("CREATE TABLE IF NOT EXISTS facts (id TEXT PRIMARY KEY, topic TEXT, content TEXT, timestamp REAL)")
conn.execute("INSERT OR REPLACE INTO facts VALUES (?, ?, ?, ?)", ("F-LON-01", "Telomeres", "CRISPR Therapy 2026", time.time()))
conn.execute("INSERT OR REPLACE INTO facts VALUES (?, ?, ?, ?)", ("F-LON-02", "Coffee", "Pro-stability (Study A)", time.time()))
conn.commit()
conn.close()
print("✅ FactGraph Updated")
