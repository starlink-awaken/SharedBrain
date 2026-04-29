# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""JSON-LD -> FactGraph 写入器。

读取 parse_*.py 输出的 JSON-LD 文件，写入 fact_graph.db。
支持增量注入（重复检测）。
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC
from pathlib import Path
from typing import Any

# 添加项目根到路径
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))


def _content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def inject_jsonld(jsonld_path: str, db_path: str | None = None) -> dict[str, Any]:
    """将 JSON-LD 文件写入 FactGraph。"""
    if db_path is None:
        db_path = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")

    jsonld_file = Path(jsonld_path)
    if not jsonld_file.exists():
        return {"status": "error", "message": f"文件不存在: {jsonld_path}"}

    with open(jsonld_file, encoding="utf-8") as f:
        data = json.load(f)

    facts = data.get("facts", [])
    if not facts:
        return {"status": "error", "message": "JSON-LD 中无 facts 数据"}

    try:
        from organs.D_Memory.organs.fact_graph import FactGraph  # noqa: F401
        return _inject_via_factgraph(facts, db_path, jsonld_file.name)
    except ImportError:
        return _inject_via_sqlite(facts, db_path, jsonld_file.name)


def _inject_via_factgraph(facts: list[dict[str, Any]], db_path: str, source_name: str) -> dict[str, Any]:
    """通过 FactGraph API 注入。"""
    from organs.D_Memory.organs.fact_graph import FactGraph

    fg = FactGraph(db_path=db_path)
    success_count = 0
    skip_count = 0
    errors: list[str] = []

    for fact in facts:
        sub = fact.get("topic", "unknown")
        pred = fact.get("pred", "related_to")
        obj = fact.get("content", "")
        metadata = fact.get("metadata", {})

        if _check_exists_via_sqlite(db_path, sub, pred, obj):
            skip_count += 1
            continue

        try:
            fg.add_fact(sub, pred, obj, metadata=metadata)
            success_count += 1
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            errors.append(f"{sub} -> {obj}: {exc}")

    return {
        "status": "ok",
        "source": source_name,
        "total": len(facts),
        "injected": success_count,
        "skipped": skip_count,
        "errors": errors,
        "db_path": db_path,
    }


def _check_exists_via_sqlite(db_path: str, sub: str, pred: str, obj: str) -> bool:
    """通过 SQLite 检查事实是否已存在（去重）。"""
    import sqlite3

    try:
        conn = sqlite3.connect(db_path)
        row = conn.execute(
            "SELECT 1 FROM fact_triples WHERE sub = ? AND pred = ? AND obj = ? LIMIT 1",
            (sub, pred, obj),
        ).fetchone()
        conn.close()
        return row is not None
    except sqlite3.Error:
        return False


def _inject_via_sqlite(facts: list[dict[str, Any]], db_path: str, source_name: str) -> dict[str, Any]:
    """备用方案：直接通过 SQLite 注入。"""
    import sqlite3
    import uuid
    from datetime import datetime

    db_dir = Path(db_path).parent
    db_dir.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fact_triples (
            id TEXT PRIMARY KEY,
            sub TEXT NOT NULL,
            pred TEXT NOT NULL,
            obj TEXT NOT NULL,
            metadata TEXT DEFAULT '{}',
            source_node_id TEXT DEFAULT 'local_prime',
            timestamp TEXT DEFAULT (datetime('now'))
        )
    """)

    success_count = 0
    skip_count = 0

    for fact in facts:
        sub = fact.get("topic", "unknown")
        pred = fact.get("pred", "related_to")
        obj = fact.get("content", "")

        cursor.execute(
            "SELECT id FROM fact_triples WHERE sub = ? AND pred = ? AND obj = ?",
            (sub, pred, obj),
        )
        if cursor.fetchone():
            skip_count += 1
            continue

        fact_id = fact.get("id") or str(uuid.uuid4())
        metadata = json.dumps(fact.get("metadata", {}), ensure_ascii=False)
        timestamp = datetime.now(UTC).isoformat()

        cursor.execute(
            """
            INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (fact_id, sub, pred, obj, metadata, "local_prime", timestamp),
        )
        success_count += 1

    conn.commit()
    conn.close()

    return {
        "status": "ok",
        "source": source_name,
        "total": len(facts),
        "injected": success_count,
        "skipped": skip_count,
        "errors": [],
        "db_path": db_path,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 ingest_to_factgraph.py <jsonld_path> [db_path]")
        sys.exit(1)

    jsonld_path = sys.argv[1]
    db_path = sys.argv[2] if len(sys.argv) > 2 else None

    result = inject_jsonld(jsonld_path, db_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
