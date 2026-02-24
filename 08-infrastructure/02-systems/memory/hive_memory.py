import sqlite3
import contextlib
import os


class HiveMemory:
    """
    Unified Persistence Layer for SharedBrain V5.0.
    Handles SQLite connections and transactions for the Economy, Resonance, and Residuals.
    """

    def __init__(self, db_path="hive_memory.db"):
        self.db_path = db_path
        self.init_db()

    @contextlib.contextmanager
    def transaction(self):
        """Context manager for atomic SQLite transactions."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn.cursor()
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_db(self):
        """Initialize the database schema."""
        with self.transaction() as cursor:
            # Agents Table (EU and Reputation)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agents (
                    agent_id TEXT PRIMARY KEY,
                    eu_balance REAL DEFAULT 0.0,
                    reputation REAL DEFAULT 0.0
                )
            """)
            # Resonance Buckets Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS resonance_buckets (
                    agent_id TEXT PRIMARY KEY,
                    tokens REAL DEFAULT 0.0,
                    last_refill REAL
                )
            """)
            # Role Residuals Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS role_residuals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role_class TEXT,
                    trait TEXT,
                    timestamp REAL
                )
            """)

    def execute_read(self, query, params=()):
        """Execute a read query and return results."""
        with self.transaction() as cursor:
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def execute_write(self, query, params=()):
        """Execute a write query."""
        with self.transaction() as cursor:
            cursor.execute(query, params)
