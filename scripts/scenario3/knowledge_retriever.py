"""多源知识检索器 — 组合 FactGraph 查询 + 原始数据源重解析。"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")
PERSONAL_DATA = {
    "wechat": PROJECT_ROOT / "data" / "personal_ingest" / "wechat_parsed.jsonld",
    "notes": PROJECT_ROOT / "data" / "personal_ingest" / "notes_parsed.jsonld",
    "bookmarks": PROJECT_ROOT / "data" / "personal_ingest" / "bookmarks_parsed.jsonld",
}


def query_factgraph(conn: sqlite3.Connection, topics: list[str], limit: int = 50) -> list[dict[str, Any]]:
    cursor = conn.cursor()
    seen_ids: set[str] = set()
    results = []

    for topic in topics:
        q = topic.lower()
        cursor.execute("""
            SELECT id, sub, pred, obj, metadata, source_node_id
            FROM fact_triples
            WHERE LOWER(sub) LIKE ? OR LOWER(obj) LIKE ? OR LOWER(pred) LIKE ?
            LIMIT ?
        """, (f"%{q}%", f"%{q}%", f"%{q}%", limit))
        rows = cursor.fetchall()

        for r in rows:
            if r[0] in seen_ids:
                continue
            seen_ids.add(r[0])
            try:
                meta = json.loads(r[4]) if isinstance(r[4], str) else r[4]
            except (json.JSONDecodeError, TypeError):
                meta = {}
            results.append({
                "id": r[0], "sub": r[1], "pred": r[2], "obj": r[3],
                "source": meta.get("source", "unknown"),
                "confidence": meta.get("confidence", 0.5),
                "council_weight": meta.get("council_weight"),
                "source_node": r[5],
            })

    return results


def scan_raw_sources(topics: list[str]) -> dict[str, list[dict]]:
    raw_results: dict[str, list[dict]] = {"wechat": [], "notes": [], "bookmarks": []}

    for source_name, path in PERSONAL_DATA.items():
        if not path.exists():
            continue
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            facts = data.get("facts", [])
            for fact in facts:
                content = json.dumps(fact, ensure_ascii=False).lower()
                if any(t.lower() in content for t in topics):
                    raw_results[source_name].append(fact)
        except (json.JSONDecodeError, FileNotFoundError):
            pass

    return raw_results


def retrieve(question: str, topics: list[str] | None = None) -> dict[str, Any]:
    if topics is None:
        import re
        stop_words = {"分析", "总结", "生成", "查询", "检索", "比较", "我的", "什么", "如何",
                      "哪些", "这个", "那个", "一个", "可以", "进行", "使用", "需要"}
        # Pre-split Chinese compound words on common delimiters
        text = re.sub(r"([一-鿿])([和与的在了是对有对把被让从到])([一-鿿])", r"\1 \2 \3", question)
        # Split CJK and Latin tokens separately to handle mixed queries like "Rust和Go的学习对比"
        words = re.findall(r"[一-鿿]+|[a-zA-Z0-9_]+", text)
        topics = list({w for w in words if w not in stop_words and len(w) >= 2}) or [question]

    print(f"检索主题: {topics}")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        graph_results = query_factgraph(conn, topics)
    finally:
        conn.close()
    print(f"  FactGraph 命中: {len(graph_results)} 条")

    raw_results = scan_raw_sources(topics)
    raw_total = sum(len(v) for v in raw_results.values())
    print(f"  原始数据源命中: {raw_total} 条")

    # 按实体分类
    entities: dict[str, dict] = {}
    for fact in graph_results:
        sub = fact["sub"]
        if sub not in entities:
            entities[sub] = {"entity": sub, "facts": [], "sources": set(), "council_weights": []}
        entities[sub]["facts"].append(fact)
        entities[sub]["sources"].add(fact.get("source", "unknown"))
        if fact.get("council_weight") is not None:
            entities[sub]["council_weights"].append(fact["council_weight"])

    return {
        "question": question,
        "topics": topics,
        "total_graph_hits": len(graph_results),
        "total_raw_hits": raw_total,
        "graph_results": graph_results,
        "raw_sources": {k: {"count": len(v)} for k, v in raw_results.items()},
        "entities": {k: {
            "entity": v["entity"],
            "fact_count": len(v["facts"]),
            "sources": list(v["sources"]),
            "has_council_weights": len(v["council_weights"]) > 0,
        } for k, v in entities.items()},
    }


def format_retrieval(result: dict[str, Any]) -> str:
    lines = [
        "# 多源知识检索结果",
        "",
        f"**问题:** {result['question']}",
        f"**检索主题:** {', '.join(result['topics'])}",
        f"**FactGraph 命中:** {result['total_graph_hits']} 条",
        f"**原始数据源命中:** {result['total_raw_hits']} 条",
        "",
        "## 实体分布",
        "",
        "| 实体 | 事实数 | 来源 | Council权重 |",
        "|------|--------|------|-------------|",
    ]
    for name, ent in sorted(result.get("entities", {}).items()):
        cw = "✅" if ent.get("has_council_weights") else "—"
        sources = ", ".join(ent["sources"][:3])
        lines.append(f"| {name} | {ent['fact_count']} | {sources} | {cw} |")

    lines.extend([
        "",
        "## 详细事实 (前15条)",
        "",
        "| 实体 | 谓词 | 内容 | 来源 | 置信度 |",
        "|------|------|------|------|--------|",
    ])
    for fact in result["graph_results"][:15]:
        obj_short = fact["obj"][:50]
        lines.append(f"| {fact['sub']} | {fact['pred']} | {obj_short} | {fact['source']} | {fact['confidence']} |")

    return "\n".join(lines)


def main() -> None:
    question = sys.argv[1] if len(sys.argv) > 1 else "分析我对编程语言的学习模式"
    result = retrieve(question)
    print(format_retrieval(result))

    output = PROJECT_ROOT / "data" / "scenario3" / "retrieval_result.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存: {output}")


if __name__ == "__main__":
    main()
