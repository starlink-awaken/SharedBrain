"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Builder'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: UniversalGCScanner — 扫描所有12个域的过期数据
Tags:
- gc
- universal
- scanner
- cross-domain
Authority: docs/improvement_plan_unified.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Universal GC Scanner ≡ Scanner
# 内涵 ≝ {Universal, GC, Scanner, CrossDomain}
# 外延 ≝ {s | s ∈ D-Excretion ∧ scans(s, AllDomains)}
# 功能 ⊢ {ScanAllDomains, DetectExpired, GenerateCleanupPlan}
# =============================================================================

import json
import logging
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"
        def initialize(self): self._status = "active"
        def shutdown(self): self._status = "inactive"
        def call(self, *a, **kw): return {}
        @property
        def status(self): return getattr(self, "_status", "inactive")
        @status.setter
        def status(self, v): self._status = v

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class DomainDatabase:
    """单个域的数据库配置"""
    domain: str
    db_name: str
    db_path: Path
    tables: list[str] = field(default_factory=list)
    ttl_columns: list[str] = field(default_factory=lambda: ["expires_at", "ttl", "expired_at"])


@dataclass
class ExpiredItem:
    """检测到的过期项"""
    id: str
    domain: str
    database: str
    table: str
    row_id: int
    reason: str
    expired_at: float | None = None
    size_bytes: int = 0
    dependencies: list[str] = field(default_factory=list)


@dataclass
class ScanReport:
    """扫描报告"""
    scan_id: str
    started_at: float
    completed_at: float | None = None
    total_databases: int = 0
    total_tables: int = 0
    total_rows_scanned: int = 0
    expired_items: list[ExpiredItem] = field(default_factory=list)
    errors: list[dict] = field(default_factory=list)
    
    @property
    def expired_count(self) -> int:
        return len(self.expired_items)
    
    @property
    def total_size_bytes(self) -> int:
        return sum(item.size_bytes for item in self.expired_items)


# ---------------------------------------------------------------------------
# Universal GC Scanner
# ---------------------------------------------------------------------------

class UniversalGCScanner(BaseMembrane):
    """扫描所有12个域的过期数据
    
    覆盖域:
    - D-Memory, D-Economy, D-Immunity, D-Excretion (原有)
    - D-Execution, D-Gateway, D-Genesis, D-Governance (新增)
    - D-Harvest, D-KnowledgeIntegration, D-Logos, D-Monitoring (新增)
    """
    
    # 12域完整数据库映射
    DOMAIN_DB_MAP: dict[str, list[str]] = {
        # 原有4域
        "D-Memory": ["traces.db", "facts.db", "vectors.db", "episodes.db"],
        "D-Economy": ["metabolic.db", "reputation.db", "amm.db", "transactions.db"],
        "D-Immunity": ["audit_log.db", "threats.db", "quarantine.db", "policies.db"],
        "D-Excretion": ["archives.db", "gc_log.db"],
        # 新增8域
        "D-Execution": ["tasks.db", "workers.db", "swarms.db", "ledger.db", "intents.db"],
        "D-Gateway": ["p2p.db", "federation.db", "mcp.db", "routes.db", "sessions.db"],
        "D-Genesis": ["evolution.db", "dna.db", "retro.db", "exploration.db"],
        "D-Governance": ["proposals.db", "votes.db", "adrs.db", "retrospectives.db"],
        "D-Harvest": ["sources.db", "schedules.db", "crawls.db", "content.db"],
        "D-KnowledgeIntegration": ["pipelines.db", "bridges.db", "mappings.db"],
        "D-Logos": ["validations.db", "truths.db", "contracts.db"],
        "D-Monitoring": ["metrics.db", "alerts.db", "slo.db", "traces.db"],
    }
    
    # TTL列名变体
    TTL_COLUMN_VARIANTS = [
        "expires_at", "expire_at", "expired_at",
        "ttl", "time_to_live",
        "valid_until", "valid_to",
        "created_at + ttl",  # 计算列
    ]
    
    def __init__(self, root: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/universal_gc_scanner.py")
        self.root = Path(root or ".")
        self._scan_history: list[ScanReport] = []
        
    def _resolve_db_path(self, domain: str, db_name: str) -> Path | None:
        """解析数据库路径"""
        try:
            # 尝试使用 ProjectPaths
            domain_lower = domain.replace("D-", "").lower()
            path = ProjectPaths.get_db_path(domain_lower, db_name)
            resolved = self.root / str(path)
            if resolved.exists():
                return resolved
        except Exception:
            pass
        
        # 回退到标准路径
        fallback = self.root / "data" / "db" / "organs" / domain_lower / db_name
        if fallback.exists():
            return fallback
            
        return None
    
    def _get_tables(self, conn: sqlite3.Connection) -> list[str]:
        """获取数据库中的所有表"""
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        return [row[0] for row in cursor.fetchall()]
    
    def _get_ttl_columns(self, conn: sqlite3.Connection, table: str) -> list[str]:
        """获取表中的TTL相关列"""
        cursor = conn.execute(f"PRAGMA table_info({table})")
        columns = [row[1].lower() for row in cursor.fetchall()]
        
        ttl_cols = []
        for col in columns:
            if any(variant in col for variant in self.TTL_COLUMN_VARIANTS):
                ttl_cols.append(col)
        return ttl_cols
    
    def _check_expired_rows(
        self, 
        conn: sqlite3.Connection, 
        table: str, 
        ttl_col: str,
        domain: str,
        db_name: str
    ) -> list[ExpiredItem]:
        """检查表中过期行"""
        expired: list[ExpiredItem] = []
        now = time.time()
        
        try:
            # 尝试直接查询过期时间
            cursor = conn.execute(
                f"SELECT rowid, {ttl_col}, * FROM {table} WHERE {ttl_col} < ?",
                (now,)
            )
            
            for row in cursor.fetchall():
                row_id = row[0]
                expired_at = row[1]
                
                # 估算行大小 (简化计算)
                size = len(json.dumps(row, default=str).encode())
                
                item = ExpiredItem(
                    id=f"{domain}:{db_name}:{table}:{row_id}",
                    domain=domain,
                    database=db_name,
                    table=table,
                    row_id=row_id,
                    reason=f"{ttl_col}_expired",
                    expired_at=expired_at,
                    size_bytes=size
                )
                expired.append(item)
                
        except sqlite3.Error as e:
            _log.warning(f"Error checking expired rows in {table}: {e}")
            
        return expired
    
    def scan_domain(self, domain: str, dry_run: bool = True) -> list[ExpiredItem]:
        """扫描单个域的过期数据"""
        expired_items: list[ExpiredItem] = []
        db_names = self.DOMAIN_DB_MAP.get(domain, [])
        
        for db_name in db_names:
            db_path = self._resolve_db_path(domain, db_name)
            if not db_path:
                _log.debug(f"Database not found: {domain}/{db_name}")
                continue
                
            try:
                conn = sqlite3.connect(str(db_path))
                conn.row_factory = sqlite3.Row
                
                tables = self._get_tables(conn)
                for table in tables:
                    ttl_cols = self._get_ttl_columns(conn, table)
                    for ttl_col in ttl_cols:
                        items = self._check_expired_rows(
                            conn, table, ttl_col, domain, db_name
                        )
                        expired_items.extend(items)
                        
                conn.close()
                
            except sqlite3.Error as e:
                _log.warning(f"Error scanning {db_path}: {e}")
                
        return expired_items
    
    def scan_all(self, dry_run: bool = True) -> ScanReport:
        """扫描所有域"""
        scan_id = f"scan_{int(time.time())}"
        started_at = time.time()
        
        report = ScanReport(
            scan_id=scan_id,
            started_at=started_at
        )
        
        all_domains = list(self.DOMAIN_DB_MAP.keys())
        report.total_databases = sum(len(dbs) for dbs in self.DOMAIN_DB_MAP.values())
        
        for domain in all_domains:
            try:
                items = self.scan_domain(domain, dry_run=dry_run)
                report.expired_items.extend(items)
                _log.info(f"Scanned {domain}: {len(items)} expired items")
            except Exception as e:
                report.errors.append({"domain": domain, "error": str(e)})
                _log.error(f"Failed to scan {domain}: {e}")
        
        report.completed_at = time.time()
        self._scan_history.append(report)
        
        return report
    
    def get_scan_statistics(self) -> dict:
        """获取扫描统计"""
        base_stats = {
            "total_scans": len(self._scan_history),
            "domains_covered": len(self.DOMAIN_DB_MAP),
            "coverage_percentage": 100.0,  # 12/12 domains
        }
        
        if not self._scan_history:
            return base_stats
            
        latest = self._scan_history[-1]
        base_stats.update({
            "latest_scan_id": latest.scan_id,
            "latest_expired_count": latest.expired_count,
            "latest_total_size_mb": latest.total_size_bytes / (1024 * 1024),
        })
        return base_stats
    
    def generate_cleanup_plan(
        self, 
        report: ScanReport,
        max_items_per_batch: int = 100
    ) -> list[list[ExpiredItem]]:
        """生成分批清理计划"""
        items = report.expired_items
        batches = []
        
        for i in range(0, len(items), max_items_per_batch):
            batch = items[i:i + max_items_per_batch]
            batches.append(batch)
            
        return batches


# ---------------------------------------------------------------------------
# CLI interface
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    scanner = UniversalGCScanner()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--stats":
        stats = scanner.get_scan_statistics()
        print(json.dumps(stats, indent=2))
    else:
        print("🔍 Starting universal GC scan...")
        report = scanner.scan_all(dry_run=True)
        
        print(f"\n📊 Scan Complete")
        print(f"   Scan ID: {report.scan_id}")
        print(f"   Duration: {report.completed_at - report.started_at:.2f}s")
        print(f"   Expired Items: {report.expired_count}")
        print(f"   Total Size: {report.total_size_bytes / 1024:.2f} KB")
        
        if report.expired_items:
            print(f"\n📋 First 5 expired items:")
            for item in report.expired_items[:5]:
                print(f"   - {item.id} ({item.reason})")
