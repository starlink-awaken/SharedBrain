from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Sqlite Plugin ≡ Test
# 内涵 ≝ {Test, Sqlite, Plugin}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSqlitePlugin)}
# 功能 ⊢ {Test_Sqlite, Sqlite_Plugin, Plugin_Init}
# =============================================================================
import os
import tempfile
import unittest

from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import SQLiteRelationalPlugin
from nucleus.Z_Microkernel.infrastructure.storage.storage_exceptions import TransactionFailedError


class TestSQLiteRelationalPlugin(unittest.TestCase):
    def setUp(self):
        self.fd, self.db_path = tempfile.mkstemp()
        self.provider = SQLiteRelationalPlugin(self.db_path)
        self.provider.connect()
        self.provider.execute("CREATE TABLE test_tbl (id INTEGER PRIMARY KEY, name TEXT)")

    def tearDown(self):
        self.provider.disconnect()
        os.close(self.fd)
        os.remove(self.db_path)

    def test_basic_crud(self):
        self.provider.execute("INSERT INTO test_tbl (name) VALUES (?)", ("Alice",))
        self.provider.execute_many(
            "INSERT INTO test_tbl (name) VALUES (?)", [("Bob",), ("Charlie",)]
        )

        results = self.provider.query("SELECT * FROM test_tbl ORDER BY id")
        self.assertEqual(len(results), 3)
        self.assertEqual(results[0]["name"], "Alice")
        self.assertEqual(results[2]["name"], "Charlie")

        one = self.provider.query_one("SELECT * FROM test_tbl WHERE id=?", (2,))
        self.assertEqual(one["name"], "Bob")

    def test_transaction_rollback(self):
        try:
            with self.provider.begin_transaction() as conn:
                conn.execute("INSERT INTO test_tbl (name) VALUES (?)", ("Dave",))
                raise ValueError("Simulated failure")
        except ValueError:
            pass

        results = self.provider.query("SELECT * FROM test_tbl WHERE name=?", ("Dave",))
        self.assertEqual(len(results), 0)

    def test_begin_transaction_closes_connection_on_exit(self):
        with self.provider.begin_transaction() as conn:
            conn.execute("INSERT INTO test_tbl (name) VALUES (?)", ("Eve",))

        with self.assertRaisesRegex(Exception, "closed"):
            conn.execute("SELECT 1")

    def test_exception_wrapping(self):
        with self.assertRaises(TransactionFailedError):
            self.provider.execute("SELECT * FROM non_existent_table")


if __name__ == "__main__":
    unittest.main()
