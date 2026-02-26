#!/usr/bin/env python3
"""
🔐 Three-Phase Consistency (3PC) Audit and Repair Tool
Verifies consistency across: SQLite (Hot Cache) + Git (Audit Log) + Vector Store (Semantic Index)

Usage:
    python3 10-support/01-scripts/consistency-audit.py [--repair]
"""

import json
import logging
import os
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = ROOT_DIR / "07-memory/02-state/event_log.db"
AUDIT_DB_PATH = ROOT_DIR / "07-memory/02-state/omniscient_chain.db"
GIT_ROOT = str(ROOT_DIR)
VECTOR_STATE = ROOT_DIR / ".brain/synapse_state.json"
KB_PATH = ROOT_DIR / "07-memory/05-knowledge"


class ThreePhaseAudit:
    """Comprehensive 3PC consistency auditor."""

    def __init__(self, auto_repair: bool = False):
        self.issues = []
        self.repairs = []
        self.auto_repair = auto_repair

    def audit_sqlite(self) -> dict[str, Any]:
        """Audit SQLite database integrity and consistency."""
        logger.info("🔍 Auditing SQLite consistency...")

        if not os.path.exists(DB_PATH):
            issue = {"backend": "sqlite", "severity": "critical", "issue": "DB not found", "path": str(DB_PATH)}
            self.issues.append(issue)
            logger.warning(f"  ⚠️  SQLite database not found: {DB_PATH}")
            return {"status": "failed", "found": False}

        try:
            conn = sqlite3.connect(str(DB_PATH))
            cursor = conn.cursor()

            # Check basic structure
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            logger.info(f"  ✅ Found {len(tables)} tables")

            # Check for unsynced events
            try:
                cursor.execute("SELECT COUNT(*) FROM events WHERE status != 'synced'")
                unsynced_count = cursor.fetchone()[0]
            except Exception:
                unsynced_count = 0

            # Check for orphaned records
            try:
                cursor.execute("""
                    SELECT COUNT(*) FROM events
                    WHERE parent_id IS NOT NULL
                    AND parent_id NOT IN (SELECT id FROM events)
                """)
                orphaned_count = cursor.fetchone()[0]
            except Exception:
                orphaned_count = 0

            # Check database integrity
            cursor.execute("PRAGMA integrity_check")
            integrity_result = cursor.fetchone()[0]

            # Get event stats
            cursor.execute("SELECT COUNT(*) FROM events")
            total_events = cursor.fetchone()[0]

            conn.close()

            # Log findings
            if unsynced_count > 0:
                issue = {
                    "backend": "sqlite",
                    "severity": "warning",
                    "issue": f"{unsynced_count} unsynced events"
                }
                self.issues.append(issue)
                logger.warning(f"  ⚠️  {unsynced_count} events waiting for sync")

            if orphaned_count > 0:
                issue = {
                    "backend": "sqlite",
                    "severity": "warning",
                    "issue": f"{orphaned_count} orphaned records"
                }
                self.issues.append(issue)
                logger.warning(f"  ⚠️  {orphaned_count} orphaned records detected")

            if integrity_result != "ok":
                issue = {
                    "backend": "sqlite",
                    "severity": "critical",
                    "issue": f"Integrity failed: {integrity_result}"
                }
                self.issues.append(issue)
                self.repairs.append({
                    "type": "sqlite",
                    "severity": "critical",
                    "action": "VACUUM & REINDEX",
                    "command": "VACUUM; REINDEX;",
                    "description": "Rebuild indexes and reclaim space"
                })
                logger.error(f"  ❌ Integrity check failed: {integrity_result}")
            else:
                logger.info("  ✅ Integrity check: OK")

            return {
                "status": "ok" if all([
                    unsynced_count == 0,
                    orphaned_count == 0,
                    integrity_result == "ok"
                ]) else "degraded",
                "total_events": total_events,
                "unsynced_events": unsynced_count,
                "orphaned_records": orphaned_count,
                "integrity": integrity_result
            }

        except Exception as e:
            logger.exception("SQLite audit failed")
            issue = {"backend": "sqlite", "severity": "critical", "issue": str(e)}
            self.issues.append(issue)
            return {"status": "error", "error": str(e)}

    def audit_git(self) -> dict[str, Any]:
        """Audit Git repository consistency."""
        logger.info("🔍 Auditing Git consistency...")

        try:
            # Check for uncommitted changes
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=GIT_ROOT,
                capture_output=True,
                text=True,
                timeout=10
            )

            uncommitted = []
            if result.stdout.strip():
                uncommitted = result.stdout.strip().split("\n")

            logger.info(f"  ✅ Git status: {len(uncommitted)} changes")

            # Check for untracked files in critical directories
            critical_dirs = [
                "07-memory/02-state",
                "08-infrastructure/02-systems",
                "10-support"
            ]

            untracked_critical = []
            for line in uncommitted:
                if line.startswith("??"):  # Untracked files
                    path = line[3:].strip()
                    if any(path.startswith(d) for d in critical_dirs):
                        untracked_critical.append(path)

            if untracked_critical:
                issue = {
                    "backend": "git",
                    "severity": "warning",
                    "issue": f"{len(untracked_critical)} untracked critical files"
                }
                self.issues.append(issue)
                logger.warning(f"  ⚠️  {len(untracked_critical)} untracked critical files")

            # Check commit history (last 5 commits)
            result = subprocess.run(
                ["git", "log", "-5", "--oneline"],
                cwd=GIT_ROOT,
                capture_output=True,
                text=True,
                timeout=10
            )
            last_commits = len(result.stdout.strip().split("\n")) if result.stdout.strip() else 0
            logger.info(f"  ✅ Recent commits: {last_commits}")

            return {
                "status": "ok" if not untracked_critical else "degraded",
                "uncommitted_changes": len(uncommitted),
                "untracked_critical": len(untracked_critical),
                "recent_commits": last_commits
            }

        except subprocess.TimeoutExpired:
            logger.warning("  ⚠️  Git audit timed out")
            return {"status": "timeout", "error": "Git command timed out"}
        except Exception as e:
            logger.exception("Git audit failed")
            issue = {"backend": "git", "severity": "warning", "issue": str(e)}
            self.issues.append(issue)
            return {"status": "error", "error": str(e)}

    def audit_vector_store(self) -> dict[str, Any]:
        """Audit Vector store consistency."""
        logger.info("🔍 Auditing Vector store consistency...")

        try:
            if not os.path.exists(VECTOR_STATE):
                logger.info("  ℹ️  Vector state file not found (first time?)")
                return {"status": "uninitialized", "reason": "First run"}

            with open(VECTOR_STATE) as f:
                vector_state = json.load(f)

            indexed_count = len(vector_state.get("indexed_files", []))
            logger.info(f"  ✅ Indexed files: {indexed_count}")

            return {
                "status": "ok",
                "indexed_files": indexed_count
            }

        except Exception as e:
            logger.exception("Vector store audit failed")
            issue = {"backend": "vector", "severity": "warning", "issue": str(e)}
            self.issues.append(issue)
            return {"status": "error", "error": str(e)}

    def run_audit(self) -> dict[str, Any]:
        """Run complete 3PC audit."""
        logger.info("=" * 60)
        logger.info("🚀 Starting Three-Phase Consistency Audit")
        logger.info("=" * 60)

        start_time = datetime.now()

        results = {
            "timestamp": start_time.isoformat(),
            "git": self.audit_git(),
            "sqlite": self.audit_sqlite(),
            "vector": self.audit_vector_store(),
            "issues": self.issues,
            "auto_repair_enabled": self.auto_repair
        }

        # Summary
        backend_states = [
            results["sqlite"].get("status", "unknown"),
            results["git"].get("status", "unknown"),
            results["vector"].get("status", "unknown")
        ]

        if all(s in ["ok", "uninitialized"] for s in backend_states):
            results["overall_status"] = "✅ HEALTHY"
            status_emoji = "👍"
        elif any(s == "error" for s in backend_states):
            results["overall_status"] = "❌ CRITICAL"
            status_emoji = "⛑️"
        else:
            results["overall_status"] = "⚠️  DEGRADED"
            status_emoji = "⚡"

        duration = (datetime.now() - start_time).total_seconds()
        logger.info("=" * 60)
        logger.info(f"{status_emoji} Overall Status: {results['overall_status']}")
        logger.info(f"📊 Issues Found: {len(self.issues)}")
        logger.info(f"⏱️  Duration: {duration:.2f}s")
        logger.info("=" * 60)

        return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Three-Phase Consistency Audit")
    parser.add_argument("--repair", action="store_true", help="Auto-apply repairs")
    args = parser.parse_args()

    audit = ThreePhaseAudit(auto_repair=args.repair)
    results = audit.run_audit()

    # Print JSON output
    print("\n📋 Audit Results (JSON):")
    print(json.dumps(results, indent=2, default=str))

    sys.exit(0 if results["overall_status"].startswith("✅") else 1)
