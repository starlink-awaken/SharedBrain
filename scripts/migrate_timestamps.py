# ---
# domain: scripts
# layer: tool
# status: active
# ---
"""将 FactGraph 中 float UNIX 时间戳迁移为 ISO 8601 字符串。"""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

DB = "data/db/organs/memory/fact_graph.db"


def migrate(db_path: str | None = None) -> dict:
    """迁移 float timestamp 到 ISO 8601。

    Returns:
        迁移统计: {total, migrated, skipped, errors}
    """
    if db_path is None:
        db_path = DB
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 统计
    total = cursor.execute(
        "SELECT COUNT(*) FROM fact_triples WHERE typeof(timestamp) = 'real'"
    ).fetchone()[0]
    rows = cursor.execute("""
        SELECT rowid, timestamp FROM fact_triples
        WHERE typeof(timestamp) = 'real'
    """).fetchall()

    migrated = 0
    errors = []
    for rowid, ts in rows:
        try:
            iso = datetime.fromtimestamp(float(ts), tz=UTC).isoformat()
            cursor.execute("UPDATE fact_triples SET timestamp = ? WHERE rowid = ?", (iso, rowid))
            migrated += 1
        except (ValueError, OSError, TypeError) as exc:
            errors.append(f"rowid={rowid}: {exc}")

    conn.commit()
    conn.close()

    result = {"total": total, "migrated": migrated, "errors": errors}
    return result


def verify(db_path: str | None = None) -> dict:
    """验证迁移后状态。"""
    if db_path is None:
        db_path = DB
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    types = cursor.execute("SELECT DISTINCT typeof(timestamp) FROM fact_triples").fetchall()
    total = cursor.execute("SELECT COUNT(*) FROM fact_triples").fetchone()[0]
    null_count = cursor.execute(
        "SELECT COUNT(*) FROM fact_triples WHERE timestamp IS NULL"
    ).fetchone()[0]
    conn.close()
    return {
        "timestamp_types": [r[0] for r in types],
        "total_rows": total,
        "null_timestamps": null_count,
        "all_iso": all(r[0] == "text" for r in types),
    }


if __name__ == "__main__":
    result = migrate()
    print(f"Total float timestamps: {result['total']}")
    print(f"Migrated: {result['migrated']}")
    if result["errors"]:
        print(f"Errors: {len(result['errors'])}")
        for e in result["errors"][:5]:
            print(f"  {e}")

    v = verify()
    print(f"\nVerification: ISO-only={v['all_iso']}, types={v['timestamp_types']}")
