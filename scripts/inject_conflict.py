import sqlite3
import time

db_path = "data/db/organs/memory/fact_graph.db"
conn = sqlite3.connect(db_path)
conn.execute("INSERT OR REPLACE INTO facts VALUES (?, ?, ?, ?)", ("F-CON-01", "Coffee", "ANTI-Telomere: Found to shorten caps in heavy drinkers (Study B)", time.time()))
conn.commit()
conn.close()
print("🔥 Conflict Injected: Coffee Pros vs Cons")
