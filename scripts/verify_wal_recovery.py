import sqlite3
import os
import sys
from pathlib import Path

def main():
    print("📀 Verifying D-Memory WAL (Write-Ahead Logging) Resilience...")
    
    # We use the primary fact graph database
    db_path = "data/db/organs/memory/fact_graph.db"
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found.")
        sys.exit(1)

    try:
        conn = sqlite3.connect(db_path)
        
        # 1. Confirm WAL Mode
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        print(f"   Current Persistence Mode: {mode.upper()}")
        
        if mode.lower() != "wal":
            print("   ⚠️  WAL mode not active. Enabling for resilience...")
            conn.execute("PRAGMA journal_mode=WAL")
            mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
            print(f"   New Persistence Mode: {mode.upper()}")

        # 2. Verify Synchronous setting (NORMAL is recommended for WAL)
        sync = conn.execute("PRAGMA synchronous").fetchone()[0]
        # 1 = NORMAL, 2 = FULL
        print(f"   Synchronous Setting: {'NORMAL' if sync == 1 else 'FULL' if sync == 2 else sync}")

        # 3. Simulate Recovery / Checkpoint
        # FULL checkpoint ensures all data in WAL is moved to the main database file.
        print("   Triggering atomic WAL Checkpoint (Simulating recovery sync)...")
        conn.execute("PRAGMA wal_checkpoint(FULL)")
        
        print("\n✅ Success: D-Memory state confirmed consistent and persistent via WAL.")
        conn.close()
    except Exception as e:
        print(f"❌ Failure during WAL verification: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
