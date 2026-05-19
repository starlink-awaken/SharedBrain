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
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if __package__ in {None, ""}:
    _bootstrap_path = PROJECT_ROOT / "scripts" / "bootstrap.py"
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from scripts.bootstrap import ensure_project_root_on_sys_path


def _content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def inject_jsonld(jsonld_path: str, db_path: str | None = None) -> dict[str, Any]:
    """将 JSON-LD 文件写入 FactGraph。"""
    ensure_project_root_on_sys_path()
    from organs.D_Memory.organs.fact_graph_access import (
        FactRecord,
        resolve_fact_graph_db_path,
        write_fact_records,
    )

    if db_path is None:
        db_path = str(resolve_fact_graph_db_path())

    jsonld_file = Path(jsonld_path)
    source_name = jsonld_file.name
    if not jsonld_file.exists():
        return {"status": "error", "message": f"文件不存在: {jsonld_path}"}

    with open(jsonld_file, encoding="utf-8") as f:
        data = json.load(f)

    facts = data.get("facts", [])
    if not facts:
        return {"status": "error", "message": "JSON-LD 中无 facts 数据"}

    records = [
        FactRecord(
            subject=fact.get("topic", "unknown"),
            predicate=fact.get("pred", "related_to"),
            object=fact.get("content", ""),
            metadata=fact.get("metadata", {}),
        )
        for fact in facts
    ]
    summary = write_fact_records(records, db_path=db_path, skip_existing=True)
    return {
        "status": "ok",
        "source": source_name,
        "total": len(facts),
        "injected": summary.injected,
        "skipped": summary.skipped,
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
