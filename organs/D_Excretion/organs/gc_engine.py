from __future__ import annotations

"""
---
domain: D-Excretion
layer: organ
status: active
Version: 1.0.0
Summary: "Cognitive Garbage Collection engine for physical fact cleanup."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gc Engine ≡ Engine
# 内涵 ≝ {Gc, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, GcEngine)}
# 功能 ⊢ {Gc_Engine, Init_Gc, Validate_Engine}
# =============================================================================



import importlib
import logging
import sqlite3
import time

import psutil

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


def _get_fact_graph_proxy() -> object | None:
    """Return the lazy FactGraph proxy, or ``None`` when D-Memory is unavailable."""
    try:
        fact_graph_module = importlib.import_module("organs.D_Memory.organs.fact_graph")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        _log.warning("[GCEngine] FactGraph unavailable: %s", exc)
        return None

    get_fact_graph = getattr(fact_graph_module, "get_fact_graph", None)
    if callable(get_fact_graph):
        try:
            return get_fact_graph()
        except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            _log.warning("[GCEngine] FactGraph factory unavailable: %s", exc)
            return None

    graph = getattr(fact_graph_module, "Graph", None)
    if graph is None:
        _log.warning("[GCEngine] FactGraph module missing Graph proxy")
        return None
    return graph


class GCEngine(BaseMembrane):
    """
    [RFC-029] Spore-GC: 认知垃圾回收引擎。
    负责物理清理低价值记忆，释放系统资源。
    """

    def __init__(self, dry_run: bool = False) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/gc_engine.py")
        self.dry_run = dry_run

    def collect_garbage(self, threshold: float = 0.1) -> dict[str, object]:
        """
        扫描并清理低价值事实。
        使用流式游标以严格控制内存占用。
        """
        _log.info(f"🧹 [GCEngine] Starting GC cycle (threshold < {threshold})...")
        start_time = time.time()
        initial_mem = psutil.Process().memory_info().rss / 1024 / 1024

        deleted_count = 0
        graph = _get_fact_graph_proxy()
        if graph is None:
            return {"status": "error", "message": "FactGraph unavailable"}

        # 1. 识别垃圾
        # 我们直接访问 FactGraph 的存储后端以执行批量高效查询
        try:
            # 获取数据库连接 (RFC-029: 穿透封装以获取最高性能)
            with graph._storage.execute("SELECT 1").connection as conn:
                # 找出重要性极低且很久未访问的事实
                cursor = conn.execute(
                    "SELECT id FROM fact_triples WHERE importance < ? AND access_count < 3",
                    (threshold,),
                )

                # 分批处理以防止内存爆炸
                batch_size = 500
                while True:
                    rows = cursor.fetchmany(batch_size)
                    if not rows:
                        break

                    batch_ids = [row[0] for row in rows]

                    if not self.dry_run:
                        # 物理删除
                        conn.execute(
                            f"DELETE FROM fact_triples WHERE id IN ({','.join(['?'] * len(batch_ids))})",
                            batch_ids,
                        )
                        # 同时清理向量嵌入 (级联删除会自动处理，但我们显式确认)
                        conn.execute(
                            f"DELETE FROM fact_embeddings WHERE fact_id IN ({','.join(['?'] * len(batch_ids))})",
                            batch_ids,
                        )

                    deleted_count += len(batch_ids)
                    _log.debug(f"[GCEngine] Purged {deleted_count} facts...")

                if not self.dry_run:
                    conn.commit()
                    # 回收 SQLite 磁盘空间
                    conn.execute("VACUUM")
        except (sqlite3.Error, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error(f"❌ [GCEngine] GC failed: {e}")
            return {"status": "error", "message": str(e)}

        elapsed = time.time() - start_time
        final_mem = psutil.Process().memory_info().rss / 1024 / 1024

        _log.info(
            f"✅ [GCEngine] GC Complete. Purged: {deleted_count} facts. "
            f"Mem change: {initial_mem:.1f}MB -> {final_mem:.1f}MB. Elapsed: {elapsed:.2f}s"
        )

        return {
            "status": "success",
            "purged_count": deleted_count,
            "elapsed_s": elapsed,
            "memory_delta_mb": final_mem - initial_mem,
            "eu_recovery": deleted_count / 100.0,  # 1 EU per 100 facts
        }
