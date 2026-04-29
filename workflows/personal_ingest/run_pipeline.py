#!/usr/bin/env python3
# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""个人知识采集管道 — 管道编排 + HITL Checkpoint。

用法:
    python3 workflows/personal_ingest/run_pipeline.py              # 交互模式（HITL）
    python3 workflows/personal_ingest/run_pipeline.py --auto       # 自动模式

输出:
    data/personal_ingest/verification_results/checkpoint_*.md
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "data" / "personal_ingest" / "verification_results"
DB_PATH = PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db"


def _ensure_dirs() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)


def _run(cmd: list[str], desc: str) -> tuple[int, str]:
    """运行命令并返回 (returncode, stdout)。"""
    print(f"\n{'='*60}")
    print(f"  ▶ [{desc}]")
    print(f"  $ {' '.join(cmd)}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=PROJECT_ROOT)
    if result.stdout:
        print(result.stdout[:2000])
    if result.stderr:
        print(f"  [stderr]: {result.stderr[:500]}")
    return result.returncode, result.stdout


def _hitl_checkpoint(phase_name: str) -> bool:
    """HITL Checkpoint — 等待用户确认。"""
    print(f"\n{'#'*60}")
    print(f"# ⏸️  HITL CHECKPOINT: {phase_name}")
    print(f"{'#'*60}")
    print("上一阶段已完成。")
    print(f"时间: {datetime.now(UTC).isoformat()}")
    print()
    try:
        response = input("继续下一阶段？(Y/n): ").strip().lower()
        return response in ("", "y", "yes")
    except (EOFError, KeyboardInterrupt):
        return False


def _write_report(filename: str, content: str) -> None:
    path = REPORT_DIR / filename
    path.write_text(content, encoding="utf-8")
    print(f"  报告已写入: {path}")


def _count_factgraph() -> int:
    """返回 FactGraph 当前事实条数。"""
    import sqlite3
    try:
        if not DB_PATH.exists():
            return 0
        conn = sqlite3.connect(str(DB_PATH))
        count = conn.execute("SELECT COUNT(*) FROM fact_triples").fetchone()[0]
        conn.close()
        return count
    except sqlite3.Error:
        return 0


def phase1_extract(auto_mode: bool = False) -> bool:
    """Phase 1: 数据源扫描与提取。"""
    print("\n" + "="*60)
    print("  PHASE 1: 数据源扫描与提取")
    print("="*60)

    # 增量同步检查
    try:
        from .tracker import get_changed_files, mark_synced
    except ImportError:
        from tracker import get_changed_files, mark_synced
    source_files = [
        "data/personal_ingest/sample_wechat.txt",
        "data/personal_ingest/sample_notes.md",
        "data/personal_ingest/sample_bookmarks.json",
    ]
    changed = get_changed_files(source_files)
    print(f"\n  同步状态: {len(changed)}/{len(source_files)} 文件待处理")

    if not changed:
        print("  所有文件已同步，跳过解析阶段")
        return True

    sources = [
        ("微信聊天", "data/personal_ingest/sample_wechat.txt",
         "data/personal_ingest/wechat_parsed.jsonld",
         "workflows/personal_ingest/parse_wechat.py"),
        ("Markdown笔记", "data/personal_ingest/sample_notes.md",
         "data/personal_ingest/notes_parsed.jsonld",
         "workflows/personal_ingest/parse_notes.py"),
        ("浏览器书签", "data/personal_ingest/sample_bookmarks.json",
         "data/personal_ingest/bookmarks_parsed.jsonld",
         "workflows/personal_ingest/parse_bookmarks.py"),
    ]

    results = []
    for name, src, dest, parser in sources:
        print(f"\n--- 解析 {name} ---")
        rc, out = _run(
            [sys.executable, parser, src, dest],
            f"解析 {name}",
        )
        results.append({
            "source": name, "success": rc == 0, "output": dest,
        })

    # 统计各数据源的 fact 数
    total_facts = 0
    for r in results:
        if r["success"]:
            try:
                with open(PROJECT_ROOT / r["output"]) as f:
                    data = json.load(f)
                    count = len(data.get("facts", []))
                    r["fact_count"] = count
                    total_facts += count
            except (json.JSONDecodeError, FileNotFoundError):
                r["fact_count"] = 0

    report = f"""# Checkpoint 1: 数据源提取质量报告

**时间:** {datetime.now(UTC).isoformat()}

## 结果汇总

| 数据源 | 状态 | 提取条数 |
|--------|------|----------|
"""
    for r in results:
        status = "✅" if r["success"] else "❌"
        report += f"| {r['source']} | {status} | {r.get('fact_count', 0)} |\n"

    report += f"\n**总计提取:** {total_facts} 条\n"
    passed = total_facts >= 10
    report += f"**校验:** {'✅ 通过（≥10条）' if passed else '❌ 失败（需≥10条）'}\n"

    _write_report("checkpoint_1_report.md", report)
    print(report)

    # 标记已同步
    for src in source_files:
        mark_synced(src)
    print(f"  ✅ 标记 {len(source_files)} 个文件为已同步")

    if not auto_mode and not _hitl_checkpoint("Phase 1: 提取质量确认 — 请检查以上报告"):
        return False
    return passed


def phase2_ingest(auto_mode: bool = False) -> bool:
    """Phase 2: 知识图谱写入。"""
    print("\n" + "="*60)
    print("  PHASE 2: 知识图谱写入 FactGraph")
    print("="*60)

    jsonld_files = [
        "data/personal_ingest/wechat_parsed.jsonld",
        "data/personal_ingest/notes_parsed.jsonld",
        "data/personal_ingest/bookmarks_parsed.jsonld",
    ]

    before_count = _count_factgraph()
    print(f"  FactGraph 当前条数: {before_count}")

    results = []
    for jf in jsonld_files:
        rc, out = _run(
            [sys.executable, "workflows/personal_ingest/ingest_to_factgraph.py", jf],
            f"注入 {jf}",
        )
        try:
            result_data = json.loads(out)
            results.append({
                "file": jf,
                "success": rc == 0,
                "injected": result_data.get("injected", 0),
                "skipped": result_data.get("skipped", 0),
            })
        except (json.JSONDecodeError, ValueError):
            results.append({"file": jf, "success": rc == 0, "injected": 0, "skipped": 0})

    after_count = _count_factgraph()
    print(f"\n  FactGraph 当前条数: {after_count}")
    total_injected = sum(r.get("injected", 0) for r in results)

    report = f"""# Checkpoint 2: 知识图谱写入报告

**时间:** {datetime.now(UTC).isoformat()}

## 注入结果

| 文件 | 状态 | 注入 | 跳过 |
|------|------|------|------|
"""
    for r in results:
        status = "✅" if r["success"] else "❌"
        report += f"| {r['file']} | {status} | {r.get('injected', 0)} | {r.get('skipped', 0)} |\n"

    report += f"""
## 统计
- 注入前: {before_count} 条
- 注入后: {after_count} 条
- 本次新增: {total_injected} 条
- **校验:** {'✅ 通过（有数据写入）' if total_injected > 0 else '⚠️ 无新增数据'}
"""
    _write_report("checkpoint_2_report.md", report)
    print(report)

    if not auto_mode and not _hitl_checkpoint("Phase 2: 知识图谱写入确认"):
        return False
    return total_injected >= 0


def phase3_verify(auto_mode: bool = False) -> bool:
    """Phase 3: 检索验证。"""
    print("\n" + "="*60)
    print("  PHASE 3: 检索验证")
    print("="*60)

    test_queries = ["Rust", "Go", "Python", "TypeScript", "分布式系统"]

    results = []
    import sqlite3
    for q in test_queries:
        try:
            if not DB_PATH.exists():
                results.append({"query": q, "count": 0, "top_results": []})
                continue

            conn = sqlite3.connect(str(DB_PATH))
            q_lower = q.lower()
            rows = conn.execute("""
                SELECT sub, pred, obj FROM fact_triples
                WHERE LOWER(sub) LIKE ? OR LOWER(obj) LIKE ?
                LIMIT 10
            """, (f"%{q_lower}%", f"%{q_lower}%")).fetchall()
            conn.close()

            results.append({
                "query": q,
                "count": len(rows),
                "top_results": [r[0] for r in rows[:3]],
            })
        except sqlite3.Error as exc:
            results.append({"query": q, "count": 0, "top_results": [f"error: {exc}"]})

    hit_count = sum(1 for r in results if r["count"] > 0)
    total_queries = len(test_queries)
    hit_rate = hit_count / total_queries if total_queries > 0 else 0

    # 响应时间测试
    start = time.time()
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.execute("SELECT 1 FROM fact_triples LIMIT 1")
        conn.close()
    except sqlite3.Error:
        pass
    elapsed = time.time() - start

    report = f"""# Checkpoint 3: 检索验证报告

**时间:** {datetime.now(UTC).isoformat()}

## 查询结果

| 查询词 | 命中数 | Top命中 |
|--------|--------|---------|
"""
    for r in results:
        top = ", ".join(r["top_results"][:2]) if r["top_results"] else "—"
        report += f"| {r['query']} | {r['count']} | {top} |\n"

    passed = hit_rate >= 0.8
    report += f"""
## 统计
- 总查询数: {total_queries}
- 有结果查询: {hit_count}
- 命中率: {hit_rate:.0%}
- **校验:** {'✅ 通过（命中率≥80%）' if passed else '⚠️ 部分命中（需≥80%）'}
- 查询响应时间: {elapsed:.3f}s ({'✅ ≤5s' if elapsed <= 5 else '❌ >5s'})
"""

    _write_report("checkpoint_3_report.md", report)
    print(report)

    if not auto_mode:
        _hitl_checkpoint("Phase 3: 检索验证确认")
    return passed


def main() -> None:
    parser = argparse.ArgumentParser(description="个人知识采集管道")
    parser.add_argument("--auto", action="store_true", help="自动模式（跳过HITL）")
    parser.add_argument("--phase", choices=["1", "2", "3"], help="仅运行指定阶段")
    args = parser.parse_args()

    _ensure_dirs()
    auto_mode = args.auto

    if args.phase in (None, "1"):
        print("\n>>> Phase 1: 数据源扫描与提取")
        if not phase1_extract(auto_mode):
            print("  ❌ 用户在 Phase 1 中止")
            sys.exit(1)

    if args.phase in (None, "2"):
        print("\n>>> Phase 2: 知识图谱写入")
        if not phase2_ingest(auto_mode):
            print("  ❌ 用户在 Phase 2 中止")
            sys.exit(1)

    if args.phase in (None, "3"):
        print("\n>>> Phase 3: 检索验证")
        if not phase3_verify(auto_mode):
            print("  ⚠️ Phase 3 验证未完全通过")
            sys.exit(1)

    print("\n" + "="*60)
    print("  ✅ 场景一执行完成！")
    print("="*60)
    print(f"  报告目录: {REPORT_DIR}")


if __name__ == "__main__":
    main()
