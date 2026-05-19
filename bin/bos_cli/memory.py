from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 2.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos memory — CLI surface for HoloMemory + Knowledge Graph (PRD-006 + KG-UI)."
Tags:
  - cli
  - memory
  - holo
  - tiered
  - knowledge-graph
  - semantic-search
  - p17
  - wave1b
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory ≡ Module
# 内涵 ≝ {Memory}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Memory)}
# 功能 ⊢ {Init_Memory, Execute_Memory, Validate_Memory}
# =============================================================================



# =============================================================================
# PRD-006: Memory Surface CLI
# Exposes hot/warm/cold memory tiers via offline SQLite reads.
#
# KG-UI: Knowledge Graph UI
# Exposes NKS (Neural Knowledge Structure) capabilities via CLI:
# - Semantic search with natural language queries
# - Graph visualization and dependency analysis
# - Knowledge export in multiple formats
#
# Security: bos memory query ONLY exposes shared (warm) and genetic (cold)
# tiers by default. Private (hot/working-memory) is NEVER exposed without
# the explicit --include-private flag. This is a Guardian security condition.
# =============================================================================
import argparse
import json
import os
import sqlite3
import time
from pathlib import Path
from typing import Any

import click

from .api_client import DaemonConnectionError, bos_call
from .approval import emit_approval_journey_hints, emit_approval_preflight

# ---------------------------------------------------------------------------
# Default DB paths — resolved relative to the active BOS runtime root
# ---------------------------------------------------------------------------
_CODE_ROOT = Path(__file__).resolve().parents[2]


def _runtime_root() -> Path:
    """Resolve the active BOS runtime root for offline/daemon-consistent paths."""
    return Path(os.environ.get("BOS_ROOT", _CODE_ROOT)).resolve()


def _memory_db_defaults(root: Path | None = None) -> dict[str, Path]:
    active_root = root or _runtime_root()
    return {
        "hot": active_root / "data" / "db" / "organs" / "memory" / "memory.db",
        "warm": active_root / "data" / "db" / "memory" / "warm.db",
        "cold": active_root / "data" / "db" / "organs" / "memory" / "fact_graph.db",
        "kg": active_root / "organs" / "D-Memory" / "data" / "nks_graph.db",
        "embedding_cache": active_root / "organs" / "D-Memory" / "data" / "embedding_cache.db",
        "roles": active_root / "data" / "db" / "organs" / "memory" / "roles.db",
    }


def _load_mount_summary() -> dict[str, Any]:
    """Best-effort sovereign memory mount summary for CLI observability."""
    try:
        from organs.D_Memory.organs.memory_manager import MemoryManager

        manager = MemoryManager(agent_id="cli-observer", task_id="cli-observer")
        try:
            return manager.summarize_mounts()
        finally:
            manager.close()
    except Exception:  # noqa: BLE001
        return {}


def _load_role_mount_summary(role_id: str) -> dict[str, Any]:
    """Best-effort role-scoped sovereign memory mount summary."""
    try:
        from organs.D_Memory.organs.role_memory_manager import RoleMemoryManager

        manager = RoleMemoryManager(str(_memory_db_defaults()["roles"]))
        return manager.summarize_role_mounts(role_id)
    except Exception:  # noqa: BLE001
        return {}


# ---------------------------------------------------------------------------
# Lightweight offline reader — reads SQLite directly, no daemon required
# ---------------------------------------------------------------------------


class _OfflineMemoryReader:
    """Read memory tiers directly from SQLite without importing organ code."""

    def __init__(
        self,
        hot_db: Path | None = None,
        warm_db: Path | None = None,
        cold_db: Path | None = None,
    ) -> None:
        defaults = _memory_db_defaults()
        self.root = _runtime_root()
        self.hot_db = hot_db or defaults["hot"]
        self.warm_db = warm_db or defaults["warm"]
        self.cold_db = cold_db or defaults["cold"]

    # -------- low-level helpers --------

    def _query(self, db: Path, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        """Run a SELECT against *db* and return rows as plain dicts."""
        if not db.exists():
            return []
        try:
            conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            try:
                rows = conn.execute(sql, params).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()
        except sqlite3.OperationalError:
            return []

    # SQL injection prevention: allowed tables for dynamic queries
    _ALLOWED_TABLES = {"ltm_nodes", "warm_entries", "cold_triples", "fact_triples"}
    _ALLOWED_COLUMNS = {"created_at", "updated_at", "last_accessed", "last_modified", "status", "timestamp"}

    def _count(self, db: Path, table: str) -> int:
        if table not in self._ALLOWED_TABLES:
            raise ValueError(f"Table '{table}' not in allowed list: {self._ALLOWED_TABLES}")
        rows = self._query(db, f"SELECT COUNT(*) AS n FROM {table}")
        return int(rows[0]["n"]) if rows else 0

    def _last_activity(self, db: Path, table: str, ts_col: str) -> float | None:
        if table not in self._ALLOWED_TABLES:
            raise ValueError(f"Table '{table}' not in allowed list: {self._ALLOWED_TABLES}")
        if ts_col not in self._ALLOWED_COLUMNS:
            raise ValueError(f"Column '{ts_col}' not in allowed list: {self._ALLOWED_COLUMNS}")
        rows = self._query(db, f"SELECT MAX({ts_col}) AS ts FROM {table}")
        v = rows[0]["ts"] if rows else None
        return float(v) if v is not None else None

    # -------- tier stats --------

    def hot_tier_info(self) -> dict[str, Any]:
        count = self._count(self.hot_db, "ltm_nodes")
        last_ts = self._last_activity(self.hot_db, "ltm_nodes", "last_accessed")
        return {
            "tier": "hot",
            "label": "Working Memory (private)",
            "status": "available" if self.hot_db.exists() else "offline",
            "entries": count,
            "last_activity": last_ts,
        }

    def warm_tier_info(self) -> dict[str, Any]:
        count = self._count(self.warm_db, "warm_entries")
        last_ts = None  # warm entries have no timestamp column
        return {
            "tier": "warm",
            "label": "Shared Context",
            "status": "available" if self.warm_db.exists() else "offline",
            "entries": count,
            "last_activity": last_ts,
        }

    def cold_tier_info(self) -> dict[str, Any]:
        count = self._count(self.cold_db, "fact_triples")
        last_ts = self._last_activity(self.cold_db, "fact_triples", "timestamp")
        return {
            "tier": "cold",
            "label": "Genetic Facts",
            "status": "available" if self.cold_db.exists() else "offline",
            "entries": count,
            "last_activity": last_ts,
        }

    def all_tiers(self) -> list[dict[str, Any]]:
        return [self.hot_tier_info(), self.warm_tier_info(), self.cold_tier_info()]

    # -------- aggregate stats --------

    def stats(self) -> dict[str, Any]:
        h = self.hot_tier_info()
        w = self.warm_tier_info()
        c = self.cold_tier_info()
        total = h["entries"] + w["entries"] + c["entries"]
        return {
            "total_entries": total,
            "hot_entries": h["entries"],
            "warm_entries": w["entries"],
            "cold_entries": c["entries"],
            "hot_status": h["status"],
            "warm_status": w["status"],
            "cold_status": c["status"],
        }

    # -------- query --------

    def query_shared(self, text: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search warm (shared) tier only."""
        q = text.lower()
        rows = self._query(
            self.warm_db,
            """
            SELECT key, value, tags, metadata
            FROM warm_entries
            WHERE lower(key) LIKE ? OR lower(value) LIKE ? OR lower(tags) LIKE ?
            LIMIT ?
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%", limit),
        )
        return [dict(r, tier="shared") for r in rows]

    def query_genetic(self, text: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search cold (genetic) fact-graph tier only."""
        q = text.lower()
        rows = self._query(
            self.cold_db,
            """
            SELECT sub, pred, obj, metadata
            FROM fact_triples
            WHERE lower(sub) LIKE ? OR lower(pred) LIKE ? OR lower(obj) LIKE ?
            LIMIT ?
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%", limit),
        )
        return [dict(r, tier="genetic") for r in rows]

    def query_private(self, text: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search hot (private/working-memory) tier — requires elevated access."""
        q = text.lower()
        rows = self._query(
            self.hot_db,
            """
            SELECT key, value, importance, tags, last_accessed
            FROM ltm_nodes
            WHERE lower(key) LIKE ? OR lower(value) LIKE ? OR lower(tags) LIKE ?
            LIMIT ?
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%", limit),
        )
        return [dict(r, tier="private") for r in rows]

    def describe_query_source(self, include_private: bool = False) -> dict[str, Any]:
        tiers = [
            {"tier": "shared", "path": self.warm_db, "status": "available" if self.warm_db.exists() else "offline"},
            {"tier": "genetic", "path": self.cold_db, "status": "available" if self.cold_db.exists() else "offline"},
        ]
        if include_private:
            tiers.append(
                {
                    "tier": "private",
                    "path": self.hot_db,
                    "status": "available" if self.hot_db.exists() else "offline",
                }
            )
        return {
            "root": self.root,
            "daemon_consulted": False,
            "tiers": tiers,
        }


# ---------------------------------------------------------------------------
# Formatting helpers (no rich dependency — plain ASCII table)
# ---------------------------------------------------------------------------


def _fmt_ts(ts: float | None) -> str:
    if ts is None:
        return "—"
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
    except (OSError, OverflowError):
        return "—"


def _print_table(headers: list[str], rows: list[list[str]]) -> None:
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"
    click.echo(sep)
    click.echo(fmt.format(*headers))
    click.echo(sep)
    for row in rows:
        click.echo(fmt.format(*[str(c) for c in row]))
    click.echo(sep)


def _print_memory_query_source(source: dict[str, Any]) -> None:
    root = source.get("root")
    tiers = source.get("tiers", [])
    tier_labels = ", ".join(str(tier.get("tier", "?")) for tier in tiers) or "none"
    click.echo(f"Memory query source: local offline snapshot under {root}")
    click.echo(f"  Daemon not consulted; searched local {tier_labels} tier(s).")
    missing = [
        f"{tier.get('tier', '?')}={tier.get('path')}"
        for tier in tiers
        if tier.get("status") != "available"
    ]
    if missing:
        click.echo("  Missing local databases: " + ", ".join(missing))


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def handle_memory_tiers(args: argparse.Namespace) -> None:
    """Show hot/warm/cold tier health and entry counts."""
    reader = _OfflineMemoryReader()
    tiers = reader.all_tiers()

    if getattr(args, "json", False):
        click.echo(json.dumps(tiers, indent=2))
        return

    rows = [
        [
            t["tier"].upper(),
            t["label"],
            t["status"].upper(),
            str(t["entries"]),
            _fmt_ts(t["last_activity"]),
        ]
        for t in tiers
    ]
    _print_table(["Tier", "Label", "Status", "Entries", "Last Activity"], rows)


def handle_memory_stats(args: argparse.Namespace) -> None:
    """Show aggregate memory statistics across all tiers."""
    reader = _OfflineMemoryReader()
    stats = reader.stats()
    mount_summary = _load_mount_summary()
    role_id = getattr(args, "role_id", "")
    role_mount_summary = _load_role_mount_summary(role_id) if role_id else {}

    if getattr(args, "json", False):
        stats["mount_summary"] = mount_summary
        stats["role_mount_summary"] = role_mount_summary
        click.echo(json.dumps(stats, indent=2))
        return

    click.echo("B-OS Memory Statistics")
    click.echo("=" * 40)
    click.echo(f"  Total entries : {stats['total_entries']}")
    click.echo(f"  Hot  (private): {stats['hot_entries']}  [{stats['hot_status']}]")
    click.echo(f"  Warm (shared) : {stats['warm_entries']}  [{stats['warm_status']}]")
    click.echo(f"  Cold (genetic): {stats['cold_entries']}  [{stats['cold_status']}]")
    if mount_summary:
        click.echo()
        click.echo("Sovereign Mount Summary")
        click.echo(f"  Owner           : {mount_summary.get('owner_id', '—')}")
        click.echo(f"  Scope           : {mount_summary.get('primary_scope', '—')}")
        writable_mounts = mount_summary.get("writable_mount_ids") or []
        click.echo(
            "  Writable Mounts : "
            + (", ".join(str(mount_id) for mount_id in writable_mounts) if writable_mounts else "—")
        )
    if role_mount_summary:
        click.echo()
        click.echo("Role Mount Summary")
        click.echo(f"  Role            : {role_mount_summary.get('owner_id', '—')}")
        click.echo(f"  Scope           : {role_mount_summary.get('primary_scope', '—')}")
        writable_mounts = role_mount_summary.get("writable_mount_ids") or []
        click.echo(
            "  Writable Mounts : "
            + (", ".join(str(mount_id) for mount_id in writable_mounts) if writable_mounts else "—")
        )


def handle_memory_query(args: argparse.Namespace) -> None:
    """Query memory by text search.

    By default ONLY queries shared (warm) and genetic (cold) tiers.
    Private (hot/working-memory) is accessible only with --include-private,
    which requires elevated access and logs an audit notice.
    """
    text: str = args.query
    include_private: bool = getattr(args, "include_private", False)
    limit: int = getattr(args, "limit", 20)
    as_json: bool = getattr(args, "json", False)

    reader = _OfflineMemoryReader()
    results: list[dict[str, Any]] = []
    source = reader.describe_query_source(include_private=include_private)

    # Guardian security condition: shared + genetic only by default
    results.extend(reader.query_shared(text, limit))
    results.extend(reader.query_genetic(text, limit))

    if include_private:
        # Elevated access acknowledged — audit notice printed to stderr

        click.echo(
            "[AUDIT] --include-private accessed: private/hot tier queried. "
            "Requires elevated access.",
            err=True,
        )
        results.extend(reader.query_private(text, limit))

    if as_json:
        click.echo(json.dumps(results, indent=2))
        return

    _print_memory_query_source(source)

    if not results:
        click.echo(f"No memory entries matching '{text}'.")
        tiers_searched = "shared, genetic" + (", private" if include_private else "")
        click.echo(f"  (Tiers searched: {tiers_searched})")
        click.echo(
            "  Tip: use `bos knowledge guide --goal find-facts` when you need a route chooser."
        )
        click.echo(
            "  Then run `bos knowledge doctor --goal find-facts` for a quick readiness summary."
        )
        return

    click.echo(f"Memory query: '{text}'  —  {len(results)} result(s)")
    if not include_private:
        click.echo(
            "  [Guardian] Searching shared + genetic tiers only (use --include-private for hot tier)"
        )
    click.echo()
    for i, r in enumerate(results[:limit], 1):
        tier = r.get("tier", "?")
        if tier == "shared":
            key = r.get("key", "?")
            val = str(r.get("value", ""))[:80]
            click.echo(f"  [{i:3d}] [{tier.upper():<8s}] {key}: {val}")
        elif tier == "genetic":
            sub = r.get("sub", "?")
            pred = r.get("pred", "?")
            obj = str(r.get("obj", ""))[:60]
            click.echo(f"  [{i:3d}] [{tier.upper():<8s}] {sub} —[{pred}]→ {obj}")
        else:
            key = r.get("key", "?")
            val = str(r.get("value", ""))[:80]
            click.echo(f"  [{i:3d}] [{tier.upper():<8s}] {key}: {val}")
    click.echo()
    click.echo("Tip: use `bos knowledge guide --goal find-facts` when you need a route chooser.")
    click.echo("Then run `bos knowledge doctor --goal find-facts` for a quick readiness summary.")


# ---------------------------------------------------------------------------
# Knowledge Graph Command Handlers (KG-UI)
# ---------------------------------------------------------------------------


class _KGReader:
    """知识图谱读取器 - 直接读取NKS图数据库"""

    def __init__(
        self,
        kg_db: Path | None = None,
    ) -> None:
        self.kg_db = kg_db or _memory_db_defaults()["kg"]

    def _query(self, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        """在知识图谱数据库上执行SQL查询"""
        if not self.kg_db.exists():
            return []
        try:
            conn = sqlite3.connect(f"file:{self.kg_db}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            try:
                rows = conn.execute(sql, params).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()
        except sqlite3.OperationalError:
            return []

    def get_stats(self) -> dict[str, Any]:
        """获取知识图谱统计信息"""
        entity_count = self._query("SELECT COUNT(*) AS n FROM entities")
        relation_count = self._query("SELECT COUNT(*) AS n FROM relations")
        return {
            "entity_count": entity_count[0]["n"] if entity_count else 0,
            "relation_count": relation_count[0]["n"] if relation_count else 0,
            "status": "available" if self.kg_db.exists() else "offline",
        }

    def search_entities(self, pattern: str, limit: int = 20) -> list[dict[str, Any]]:
        """搜索实体

        注意：由于中文在JSON中被转义为Unicode，需要先读取所有数据再进行过滤
        """
        # 先获取所有实体
        all_rows = self._query(
            """
            SELECT entity_id, name, properties, source_files
            FROM entities
            WHERE is_canonical = 1
            LIMIT 5000
            """,
        )

        # 在内存中进行模式匹配
        pattern_lower = pattern.lower()
        results = []
        for row in all_rows:
            # 检查名称
            if pattern_lower in row["name"].lower():
                results.append(row)
                continue

            # 检查属性（需要解码JSON）
            try:
                props = row["properties"]
                if isinstance(props, str):
                    props_dict = json.loads(props)
                    # 检查docstring和type字段
                    docstring = props_dict.get("docstring", "")
                    if pattern_lower in docstring.lower():
                        results.append(row)
                        continue
                    entity_type = props_dict.get("type", "")
                    if pattern_lower in entity_type.lower():
                        results.append(row)
                        continue
            except (json.JSONDecodeError, TypeError):
                pass

        return results[:limit]

    def get_entity_relations(self, entity_id: str) -> list[dict[str, Any]]:
        """获取实体的关系"""
        rows = self._query(
            """
            SELECT r.relation_id, r.source_id, r.target_id, r.relation_type,
                   r.confidence, e1.name as source_name, e2.name as target_name
            FROM relations r
            JOIN entities e1 ON r.source_id = e1.entity_id
            JOIN entities e2 ON r.target_id = e2.entity_id
            WHERE r.is_canonical = 1 AND (r.source_id = ? OR r.target_id = ?)
            LIMIT 100
            """,
            (entity_id, entity_id),
        )
        return rows

    def get_top_entities(self, limit: int = 10) -> list[dict[str, Any]]:
        """获取连接数最多的实体（中心度分析）"""
        rows = self._query(
            """
            SELECT e.entity_id, e.name, e.properties,
                   (SELECT COUNT(*) FROM relations r WHERE r.source_id = e.entity_id) +
                   (SELECT COUNT(*) FROM relations r WHERE r.target_id = e.entity_id) as total_connections
            FROM entities e
            WHERE e.is_canonical = 1
            ORDER BY total_connections DESC
            LIMIT ?
            """,
            (limit,),
        )
        return rows

    def get_all_entities(self, limit: int = 1000) -> list[dict[str, Any]]:
        """获取所有实体（用于导出）"""
        rows = self._query(
            """
            SELECT entity_id, name, properties, source_files
            FROM entities
            WHERE is_canonical = 1
            LIMIT ?
            """,
            (limit,),
        )
        return rows

    def get_all_relations(self, limit: int = 5000) -> list[dict[str, Any]]:
        """获取所有关系（用于导出）"""
        rows = self._query(
            """
            SELECT r.relation_id, r.source_id, r.target_id, r.relation_type,
                   r.confidence, e1.name as source_name, e2.name as target_name
            FROM relations r
            JOIN entities e1 ON r.source_id = e1.entity_id
            JOIN entities e2 ON r.target_id = e2.entity_id
            WHERE r.is_canonical = 1
            LIMIT ?
            """,
            (limit,),
        )
        return rows


def handle_kg_search(args: argparse.Namespace) -> None:
    """语义搜索知识图谱

    使用自然语言查询知识实体，返回最相关的结果。
    支持按实体类型过滤和结果排序优化。
    """
    query: str = args.query
    limit: int = getattr(args, "limit", 20)
    entity_types: list[str] | None = getattr(args, "entity_types", None)
    as_json: bool = getattr(args, "json", False)

    reader = _KGReader()

    if not reader.kg_db.exists():
        click.echo(f"[错误] 知识图谱数据库不存在: {reader.kg_db}")
        click.echo("  提示: 请先运行代码索引以构建知识图谱")
        return

    # 执行搜索（使用LIKE进行简单匹配，语义搜索需要导入NKS模块）
    results = reader.search_entities(query, limit)

    # 按实体类型过滤
    if entity_types:
        filtered = []
        for r in results:
            props = r.get("properties", "{}")
            try:
                props_dict = json.loads(props) if isinstance(props, str) else props
                if props_dict.get("type") in entity_types:
                    filtered.append(r)
            except json.JSONDecodeError:
                pass
        results = filtered

    if as_json:
        click.echo(json.dumps(results, indent=2, ensure_ascii=False))
        return

    if not results:
        click.echo(f"未找到与 '{query}' 匹配的知识实体")
        if entity_types:
            click.echo(f"  (过滤类型: {', '.join(entity_types)})")
        return

    click.echo(f"知识图谱搜索: '{query}'  —  找到 {len(results)} 个结果")
    click.echo()

    for i, r in enumerate(results[:limit], 1):
        name = r.get("name", "?")
        entity_id = r.get("entity_id", "?")
        props = r.get("properties", "{}")
        try:
            props_dict = json.loads(props) if isinstance(props, str) else props
            entity_type = props_dict.get("type", "unknown")
            docstring = props_dict.get("docstring", "")
            if docstring:
                docstring = docstring[:100] + "..." if len(docstring) > 100 else docstring
        except json.JSONDecodeError:
            entity_type = "unknown"
            docstring = ""

        click.echo(f"  [{i:2d}] {name} ({entity_type})")
        click.echo(f"      ID: {entity_id}")
        if docstring:
            click.echo(f"      描述: {docstring}")
        click.echo()


def handle_kg_graph(args: argparse.Namespace) -> None:
    """知识图谱依赖可视化

    显示实体之间的依赖关系，支持:
    - --show-deps: 显示依赖关系
    - --entity-id: 显示特定实体的依赖
    - --top: 显示连接数最多的实体
    """
    show_deps: bool = getattr(args, "show_deps", False)
    entity_id: str | None = getattr(args, "entity_id", None)
    top_n: int = getattr(args, "top", 10)
    as_json: bool = getattr(args, "json", False)

    reader = _KGReader()

    if not reader.kg_db.exists():
        click.echo(f"[错误] 知识图谱数据库不存在: {reader.kg_db}")
        return

    if entity_id:
        # 显示特定实体的依赖关系
        entity = reader._query(
            "SELECT entity_id, name, properties FROM entities WHERE entity_id = ?", (entity_id,)
        )
        if not entity:
            click.echo(f"[错误] 未找到实体: {entity_id}")
            return

        entity = entity[0]
        relations = reader.get_entity_relations(entity_id)

        if as_json:
            click.echo(
                json.dumps({"entity": entity, "relations": relations}, indent=2, ensure_ascii=False)
            )
            return

        click.echo(f"实体: {entity['name']}")
        click.echo(f"ID: {entity['entity_id']}")
        click.echo(f"依赖关系 ({len(relations)} 个):")
        click.echo()

        # 分类显示入边和出边
        incoming = [r for r in relations if r["target_id"] == entity_id]
        outgoing = [r for r in relations if r["source_id"] == entity_id]

        if incoming:
            click.echo("  被引用 (incoming):")
            for r in incoming[:20]:
                click.echo(f"    ← {r['source_name']}  --[{r['relation_type']}]-->  ")
            click.echo()

        if outgoing:
            click.echo("  引用 (outgoing):")
            for r in outgoing[:20]:
                click.echo(f"    → {r['target_name']}  --[{r['relation_type']}]-->  ")
            click.echo()

    elif show_deps or top_n:
        # 显示连接数最多的实体
        top_entities = reader.get_top_entities(limit=top_n)

        if as_json:
            click.echo(json.dumps(top_entities, indent=2, ensure_ascii=False))
            return

        click.echo(f"知识图谱中心度分析 (Top {len(top_entities)})")
        click.echo("=" * 50)
        click.echo()

        for i, e in enumerate(top_entities, 1):
            name = e.get("name", "?")
            conn = e.get("total_connections", 0)
            props = e.get("properties", "{}")
            try:
                props_dict = json.loads(props) if isinstance(props, str) else props
                entity_type = props_dict.get("type", "unknown")
            except json.JSONDecodeError:
                entity_type = "unknown"

            click.echo(f"  [{i:2d}] {name} ({entity_type}) - {conn} 个连接")

    else:
        # 默认显示图谱统计
        stats = reader.get_stats()
        click.echo("知识图谱统计")
        click.echo("=" * 30)
        click.echo(f"  状态: {stats['status']}")
        click.echo(f"  实体数: {stats['entity_count']}")
        click.echo(f"  关系数: {stats['relation_count']}")


def handle_kg_export(args: argparse.Namespace) -> None:
    """导出知识图谱

    支持多种格式:
    - markdown: 导出为Markdown文档
    - json: 导出为JSON格式
    - csv: 导出为CSV表格
    """
    format_type: str = getattr(args, "format", "markdown")
    output_file: str | None = getattr(args, "output", None)
    limit: int = getattr(args, "limit", 1000)

    reader = _KGReader()

    if not reader.kg_db.exists():
        click.echo(f"[错误] 知识图谱数据库不存在: {reader.kg_db}")
        return

    entities = reader.get_all_entities(limit=limit)
    relations = reader.get_all_relations(limit=limit * 5)

    if format_type == "json":
        data = {
            "entities": entities,
            "relations": relations,
            "stats": reader.get_stats(),
        }
        output = json.dumps(data, indent=2, ensure_ascii=False)

    elif format_type == "markdown":
        lines = [
            "# 知识图谱导出",
            "",
            f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"实体数量: {len(entities)}",
            f"关系数量: {len(relations)}",
            "",
            "## 实体列表",
            "",
        ]

        for e in entities:
            name = e.get("name", "?")
            entity_id = e.get("entity_id", "?")
            props = e.get("properties", "{}")
            try:
                props_dict = json.loads(props) if isinstance(props, str) else props
                entity_type = props_dict.get("type", "unknown")
                docstring = props_dict.get("docstring", "")[:200]
            except json.JSONDecodeError:
                entity_type = "unknown"
                docstring = ""

            lines.append(f"### {name}")
            lines.append(f"- **ID**: `{entity_id}`")
            lines.append(f"- **类型**: {entity_type}")
            if docstring:
                lines.append(f"- **描述**: {docstring}")
            lines.append("")

        lines.extend(
            [
                "## 关系列表",
                "",
            ]
        )

        for r in relations[:500]:  # 限制关系数量
            source = r.get("source_name", "?")
            target = r.get("target_name", "?")
            rel_type = r.get("relation_type", "?")
            confidence = r.get("confidence", 1.0)
            lines.append(f"- {source} --[{rel_type}]--> {target} (置信度: {confidence:.2f})")

        output = "\n".join(lines)

    elif format_type == "csv":
        # 导出实体CSV
        lines = ["ID,Name,Type,Docstring"]
        for e in entities:
            entity_id = e.get("entity_id", "").replace(",", ";")
            name = e.get("name", "").replace(",", ";")
            props = e.get("properties", "{}")
            try:
                props_dict = json.loads(props) if isinstance(props, str) else props
                entity_type = props_dict.get("type", "unknown").replace(",", ";")
                docstring = (
                    props_dict.get("docstring", "").replace(",", ";").replace("\n", " ")[:200]
                )
            except json.JSONDecodeError:
                entity_type = "unknown"
                docstring = ""
            lines.append(f'"{entity_id}","{name}","{entity_type}","{docstring}"')

        output = "\n".join(lines)

    else:
        click.echo(f"[错误] 不支持的格式: {format_type}")
        click.echo("  支持的格式: markdown, json, csv")
        return

    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(output)
        click.echo(f"已导出到: {output_file}")
        click.echo(f"  格式: {format_type}")
        click.echo(f"  实体数: {len(entities)}")
        click.echo(f"  关系数: {len(relations)}")
    else:
        click.echo(output)


def _emit_legacy_response(result: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        payload = result.get("data", result) if result.get("status") == "success" else result
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    if result.get("status") == "approval_required":
        details: list[str] = []
        proposal_id = str(result.get("proposal_id", "") or "").strip()
        if proposal_id:
            details.append(f"proposal_id={proposal_id}")
        approval_type = str(result.get("approval_type", "") or "").strip()
        if approval_type:
            details.append(f"approval_type={approval_type}")
        blast_radius = str(result.get("blast_radius", result.get("governance_scope", "")) or "").strip()
        if blast_radius:
            details.append(f"blast_radius={blast_radius}")
        suffix = f" ({', '.join(details)})" if details else ""
        click.echo(f"[error] approval required{suffix}")
        summary = str(result.get("summary", "") or "").strip()
        if summary:
            click.echo(f"[info] Summary: {summary}")
        requested_by = str(result.get("requested_by", "") or "").strip()
        if requested_by:
            click.echo(f"[info] Requested by: {requested_by}")
        required_fields = result.get("required_fields", [])
        if isinstance(required_fields, list) and required_fields:
            click.echo(
                "[info] Required fields: "
                + ", ".join(str(field) for field in required_fields if field)
            )
        emit_approval_preflight(result, actor_label="legacy continuity")
        emit_approval_journey_hints()
        return

    if result.get("status") != "success":
        click.echo(f"[error] {result.get('message', 'legacy continuity request failed')}")
        return

    data = result.get("data", {})
    policy = result.get("policy", {})
    audit = result.get("audit", {})

    click.echo(json.dumps(data, indent=2, ensure_ascii=False))
    if policy:
        click.echo()
        click.echo(
            f"Policy: owner={policy.get('owner_domain', '?')} "
            f"blast_radius={policy.get('requested_blast_radius', '?')}"
        )
    if audit:
        click.echo(
            f"Audit: artifact={audit.get('artifact_type', '?')} "
            f"operation={audit.get('operation', '?')}"
        )


def _parse_json_argument(value: str | None) -> dict[str, Any]:
    if not value:
        return {}
    parsed = json.loads(value)
    if not isinstance(parsed, dict):
        raise click.ClickException("JSON payload must decode to an object")
    return parsed


def _call_memory_legacy_route(uri: str, payload: dict[str, Any]) -> dict[str, Any]:
    try:
        return bos_call(uri, payload)
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError) as exc:
        return {"status": "error", "message": str(exc)}


def handle_memory_legacy_export(args: argparse.Namespace) -> None:
    result = _call_memory_legacy_route(
        "bos://memory/export",
        {
            "user_id": args.user_id,
            "category": args.category,
            "format": args.format,
            "blast_radius": args.blast_radius,
        },
    )
    _emit_legacy_response(result, as_json=args.json)


def handle_memory_legacy_transfer(args: argparse.Namespace) -> None:
    payload: dict[str, Any] = {
        "action": args.action,
        "blast_radius": args.blast_radius,
        "governed": args.governed,
    }

    if args.action == "create":
        if not args.source_user_id:
            raise click.ClickException("--source-user-id is required for transfer create")
        payload["source_user_id"] = args.source_user_id
        payload["target_user_id"] = args.target_user_id
        payload["contents"] = _parse_json_argument(args.contents_json)
    elif args.action in {"apply", "validate"}:
        if not args.package_id:
            raise click.ClickException("--package-id is required for transfer apply/validate")
        payload["package_id"] = args.package_id
        if args.action == "apply":
            if not args.target_user_id:
                raise click.ClickException("--target-user-id is required for transfer apply")
            payload["target_user_id"] = args.target_user_id
    else:
        raise click.ClickException(f"Unsupported transfer action: {args.action}")

    result = _call_memory_legacy_route("bos://memory/transfer", payload)
    _emit_legacy_response(result, as_json=args.json)


def handle_memory_legacy_archive(args: argparse.Namespace) -> None:
    result = _call_memory_legacy_route(
        "bos://memory/archive",
        {
            "memory_id": args.memory_id,
            "replication_factor": args.replication_factor,
            "blast_radius": args.blast_radius,
        },
    )
    _emit_legacy_response(result, as_json=args.json)


def handle_memory_legacy_restore(args: argparse.Namespace) -> None:
    result = _call_memory_legacy_route(
        "bos://memory/restore",
        {
            "archive_id": args.archive_id,
            "blast_radius": args.blast_radius,
            "governed": args.governed,
        },
    )
    _emit_legacy_response(result, as_json=args.json)


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_memory_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """Register `bos memory` subcommand group."""
    mem = subparsers.add_parser(
        "memory",
        help="Inspect and query the three-tier HoloMemory system and Knowledge Graph (offline)",
    )
    mem_sub = mem.add_subparsers(dest="memory_cmd", metavar="<command>")
    mem_sub.required = True

    # bos memory tiers
    p_tiers = mem_sub.add_parser("tiers", help="Show tier health table (hot/warm/cold)")
    p_tiers.add_argument("--json", action="store_true", help="Output as JSON")
    p_tiers.set_defaults(func=handle_memory_tiers)

    # bos memory stats
    p_stats = mem_sub.add_parser("stats", help="Show aggregate memory statistics")
    p_stats.add_argument("--role-id", help="Also project a role-scoped mount summary")
    p_stats.add_argument("--json", action="store_true", help="Output as JSON")
    p_stats.set_defaults(func=handle_memory_stats)

    # bos memory query
    p_query = mem_sub.add_parser(
        "query",
        help="Search memory by text (shared + genetic tiers only by default)",
    )
    p_query.add_argument("query", help="Text to search for in memory")
    p_query.add_argument(
        "--include-private",
        action="store_true",
        default=False,
        help=(
            "Also search the hot/private working-memory tier. "
            "Requires elevated access — an audit notice is printed."
        ),
    )
    p_query.add_argument("--limit", type=int, default=20, help="Maximum results per tier")
    p_query.add_argument("--json", action="store_true", help="Output as JSON")
    p_query.set_defaults(func=handle_memory_query)

    # bos memory legacy
    p_legacy = mem_sub.add_parser(
        "legacy",
        help="Legacy continuity surfaces via BOS-URI runtime routes",
    )
    legacy_sub = p_legacy.add_subparsers(dest="memory_legacy_cmd", metavar="<legacy-command>")
    legacy_sub.required = True

    p_legacy_export = legacy_sub.add_parser(
        "export",
        help="Export typed continuity artifacts for a user",
    )
    p_legacy_export.add_argument("--user-id", required=True, help="User identifier to export")
    p_legacy_export.add_argument(
        "--category",
        choices=["preferences", "habits", "relationships", "knowledge", "skills"],
        help="Optional export category",
    )
    p_legacy_export.add_argument(
        "--format",
        choices=["json", "markdown", "graphql", "encrypted_json"],
        default="json",
        help="Export format",
    )
    p_legacy_export.add_argument(
        "--blast-radius",
        choices=["node", "family", "cluster"],
        default="node",
        help="Requested blast radius (default: node)",
    )
    p_legacy_export.add_argument("--json", action="store_true", help="Output as JSON")
    p_legacy_export.set_defaults(func=handle_memory_legacy_export)

    p_legacy_transfer = legacy_sub.add_parser(
        "transfer",
        help="Create/apply governed legacy continuity transfer packages",
    )
    p_legacy_transfer.add_argument(
        "--action",
        choices=["create", "apply", "validate"],
        default="create",
        help="Transfer action",
    )
    p_legacy_transfer.add_argument("--source-user-id", help="Source user identifier")
    p_legacy_transfer.add_argument("--target-user-id", help="Target user identifier")
    p_legacy_transfer.add_argument("--package-id", help="Existing package identifier")
    p_legacy_transfer.add_argument(
        "--contents-json",
        default="{}",
        help="JSON object with transferable continuity contents",
    )
    p_legacy_transfer.add_argument(
        "--blast-radius",
        choices=["node", "family", "cluster"],
        default="node",
        help="Requested blast radius (default: node)",
    )
    p_legacy_transfer.add_argument(
        "--governed",
        action="store_true",
        help="Acknowledge governed family-scope transfer/restore",
    )
    p_legacy_transfer.add_argument("--json", action="store_true", help="Output as JSON")
    p_legacy_transfer.set_defaults(func=handle_memory_legacy_transfer)

    p_legacy_archive = legacy_sub.add_parser(
        "archive",
        help="Archive a continuity artifact into eternal persistence",
    )
    p_legacy_archive.add_argument("--memory-id", required=True, help="Memory identifier")
    p_legacy_archive.add_argument(
        "--replication-factor",
        type=int,
        default=3,
        help="Replication factor for archive durability",
    )
    p_legacy_archive.add_argument(
        "--blast-radius",
        choices=["node", "family", "cluster"],
        default="node",
        help="Requested blast radius (default: node)",
    )
    p_legacy_archive.add_argument("--json", action="store_true", help="Output as JSON")
    p_legacy_archive.set_defaults(func=handle_memory_legacy_archive)

    p_legacy_restore = legacy_sub.add_parser(
        "restore",
        help="Restore a continuity archive back into active memory space",
    )
    p_legacy_restore.add_argument("--archive-id", required=True, help="Archive identifier")
    p_legacy_restore.add_argument(
        "--blast-radius",
        choices=["node", "family", "cluster"],
        default="node",
        help="Requested blast radius (default: node)",
    )
    p_legacy_restore.add_argument(
        "--governed",
        action="store_true",
        help="Acknowledge governed family-scope transfer/restore",
    )
    p_legacy_restore.add_argument("--json", action="store_true", help="Output as JSON")
    p_legacy_restore.set_defaults(func=handle_memory_legacy_restore)

    # ========================================================================
    # Knowledge Graph Commands (KG-UI)
    # ========================================================================

    # bos memory search - 语义搜索知识图谱
    p_search = mem_sub.add_parser(
        "search",
        help="语义搜索知识图谱 - 使用自然语言查询知识实体",
    )
    p_search.add_argument("query", help="自然语言查询词")
    p_search.add_argument(
        "--entity-types",
        nargs="+",
        help="按实体类型过滤 (如: function class module)",
    )
    p_search.add_argument("--limit", type=int, default=20, help="最大结果数")
    p_search.add_argument("--json", action="store_true", help="JSON格式输出")
    p_search.set_defaults(func=handle_kg_search)

    # bos memory graph - 知识图谱依赖可视化
    p_graph = mem_sub.add_parser(
        "graph",
        help="知识图谱依赖可视化 - 显示实体间依赖关系",
    )
    p_graph.add_argument(
        "--show-deps",
        action="store_true",
        help="显示依赖关系",
    )
    p_graph.add_argument(
        "--entity-id",
        help="显示特定实体的依赖关系",
    )
    p_graph.add_argument(
        "--top",
        type=int,
        default=10,
        help="显示连接数最多的N个实体",
    )
    p_graph.add_argument("--json", action="store_true", help="JSON格式输出")
    p_graph.set_defaults(func=handle_kg_graph)

    # bos memory export - 导出知识图谱
    p_export = mem_sub.add_parser(
        "export",
        help="导出知识图谱 - 支持多种格式",
    )
    p_export.add_argument(
        "--format",
        choices=["markdown", "json", "csv"],
        default="markdown",
        help="导出格式 (默认: markdown)",
    )
    p_export.add_argument(
        "--output",
        help="输出文件路径 (默认: 输出到终端)",
    )
    p_export.add_argument(
        "--limit",
        type=int,
        default=1000,
        help="最大导出实体数",
    )
    p_export.set_defaults(func=handle_kg_export)
