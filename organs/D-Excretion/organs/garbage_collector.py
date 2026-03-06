import logging
import os
import shutil
import sqlite3
import tarfile
import time
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for garbage_collector.py'
Tags:
- auto-metadata
---
"""

# garbage_collector.py

class GarbageCollector(BaseMembrane):
    """
    B-OS 排泄域核心器官：负责数据老化、空间回收与物理清理。
    依据: R2-HER-EXC-08-digital-oblivion-axiom.md
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Excretion/organs/garbage_collector.py")
        self.root = Path(os.environ.get("BOS_ROOT", "."))
        self.archive_dir = self.root / "organs/D-Excretion/data/archives"
        self.archive_dir.mkdir(parents=True, exist_ok=True)

    def run_gc_cycle(self, trace_retention_days: int = 30) -> dict[str, Any]:
        """运行一次完整的垃圾回收周期"""
        print("🧹 [Excretion] Starting GC cycle...")
        results = {"traces_purged": 0, "trash_archived": 0, "space_recovered_kb": 0}

        # 1. 清理旧 Trace
        results["traces_purged"] = self._purge_old_traces(trace_retention_days)

        # 2. 压缩 Trash
        results["trash_archived"] = self._archive_trash()

        # 3. 数据库 Vacuum
        self._vacuum_databases()

        print(f"✅ [Excretion] GC cycle complete: {results}")
        return results

    def _purge_old_traces(self, days: int) -> int:
        """从 traces.db 中物理抹除过期记录"""
        db_path = self.root / "organs/D-Memory/data/traces.db"
        if not db_path.exists():
            return 0

        cutoff = time.time() - (days * 86400)
        try:
            conn = sqlite3.connect(str(db_path))
            cursor = conn.execute("DELETE FROM neural_traces WHERE timestamp < ?", (cutoff,))
            count = cursor.rowcount
            conn.commit()
            conn.close()
            return count
        except Exception as e:
            print(f"⚠️ [Excretion] Failed to purge traces: {e}")
            return 0

    def _archive_trash(self) -> int:
        """将 .trash 目录打包并清空"""
        trash_dir = self.root / ".trash"
        if not trash_dir.exists() or not any(trash_dir.iterdir()):
            return 0

        timestamp = int(time.time())
        archive_name = f"trash_oblivion_{timestamp}.tar.gz"
        archive_path = self.archive_dir / archive_name

        count = 0
        try:
            with tarfile.open(archive_path, "w:gz") as tar:
                for item in trash_dir.iterdir():
                    tar.add(item, arcname=item.name)
                    count += 1

            # 清理原目录 (保留目录本身)
            for item in trash_dir.iterdir():
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()

            return count
        except Exception as e:
            print(f"⚠️ [Excretion] Failed to archive trash: {e}")
            return 0

    def _vacuum_databases(self):
        """执行 VACUUM 回收磁盘空间"""
        db_paths = [
            self.root / "organs/D-Memory/data/traces.db",
            self.root / "organs/D-Immunity/data/audit_log.db",
            self.root / "organs/D-Economy/data/ACT-metabolic.db",
        ]
        for path in db_paths:
            if path.exists():
                try:
                    conn = sqlite3.connect(str(path))
                    conn.execute("VACUUM")
                    conn.close()
                except Exception:
                    pass

    def validate_internal_state(self) -> bool:
        return self.archive_dir.exists()


if __name__ == "__main__":
    collector = GarbageCollector()
    collector.run_gc_cycle(trace_retention_days=0)  # 强制清理所有
