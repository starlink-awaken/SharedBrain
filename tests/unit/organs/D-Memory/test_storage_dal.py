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
# Test Storage Dal ≡ Test
# 内涵 ≝ {Test, Storage, Dal}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestStorageDal)}
# 功能 ⊢ {Test_Storage, Storage_Dal, Dal_Init}
# =============================================================================

from organs.D_Memory.organs.storage_dal import SQLiteRelationalProvider


def test_sqlite_provider_basic_ops(tmp_path):
    db_file = str(tmp_path / "test_dal.db")
    provider = SQLiteRelationalProvider(db_file)

    # 1. Execute
    provider.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, val TEXT)")
    provider.execute("INSERT INTO test (val) VALUES (?)", ("hello",))

    # 2. Fetch One
    row = provider.fetch_one("SELECT * FROM test WHERE val = ?", ("hello",))
    assert row is not None
    assert row["val"] == "hello"

    # 3. Fetch All
    provider.execute("INSERT INTO test (val) VALUES (?)", ("world",))
    rows = provider.fetch_all("SELECT * FROM test ORDER BY id ASC")
    assert len(rows) == 2
    assert rows[1]["val"] == "world"

    provider.disconnect()


def test_sqlite_provider_transaction(tmp_path):
    db_file = str(tmp_path / "test_tx.db")
    provider = SQLiteRelationalProvider(db_file)
    provider.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, val TEXT)")

    # Successful transaction
    with provider.execute("SELECT 1").connection as conn:
        conn.execute("INSERT INTO test (val) VALUES (?)", ("a",))
        conn.execute("INSERT INTO test (val) VALUES (?)", ("b",))
        conn.commit()

    assert len(provider.fetch_all("SELECT * FROM test")) == 2

    # Failed transaction (manual rollback simulated by not committing or error)
    try:
        with provider.execute("SELECT 1").connection as conn:
            conn.execute("INSERT INTO test (val) VALUES (?)", ("c",))
            raise ValueError("abort")
    except ValueError:
        pass

    # 'c' should not be there if transaction logic works (sqlite3 context manager rolls back on exception)
    assert len(provider.fetch_all("SELECT * FROM test")) == 2


def test_sqlite_provider_supports_in_memory_database():
    provider = SQLiteRelationalProvider(":memory:")

    provider.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, val TEXT)")
    provider.execute("INSERT INTO test (val) VALUES (?)", ("hello",))

    row = provider.fetch_one("SELECT val FROM test WHERE id = 1")
    assert row is not None
    assert row["val"] == "hello"

    provider.disconnect()


def test_sqlite_provider_enables_foreign_keys_by_default(tmp_path):
    provider = SQLiteRelationalProvider(str(tmp_path / "foreign_keys.db"))

    provider.connect()

    pragma_row = provider.execute("PRAGMA foreign_keys").fetchone()

    assert pragma_row is not None
    assert pragma_row[0] == 1

    provider.disconnect()


def test_sqlite_provider_uses_wal_journal_mode_by_default(tmp_path):
    provider = SQLiteRelationalProvider(str(tmp_path / "journal_mode.db"))

    provider.connect()

    pragma_row = provider.execute("PRAGMA journal_mode").fetchone()

    assert pragma_row is not None
    assert str(pragma_row[0]).lower() == "wal"

    provider.disconnect()


def test_sqlite_provider_execute_persists_writes_across_reopen(tmp_path):
    db_file = str(tmp_path / "persisted.db")
    provider = SQLiteRelationalProvider(db_file)

    provider.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, val TEXT)")
    provider.execute("INSERT INTO test (val) VALUES (?)", ("persisted",))
    provider.disconnect()

    reopened = SQLiteRelationalProvider(db_file)

    row = reopened.fetch_one("SELECT val FROM test WHERE id = 1")

    assert row is not None
    assert row["val"] == "persisted"

    reopened.disconnect()
