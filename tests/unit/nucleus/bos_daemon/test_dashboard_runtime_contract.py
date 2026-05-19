from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dashboard Runtime Contract ≡ Test
# 内涵 ≝ {Test, Dashboard, Runtime, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboardRuntimeContract)}
# 功能 ⊢ {Test_Dashboard, Dashboard_Runtime, Runtime_Init}
# =============================================================================


import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from nucleus.Z_Microkernel.infrastructure.bos_daemon import dashboard
from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

client = TestClient(app)


def _seed_registry_db(path: Path) -> None:
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE agents (
                agent_id TEXT,
                persona TEXT,
                capabilities TEXT,
                status TEXT,
                last_seen REAL
            )
            """
        )
        conn.execute(
            """
            INSERT INTO agents (agent_id, persona, capabilities, status, last_seen)
            VALUES ('agent-1', 'Operator', '["observe"]', 'ONLINE', 123.0)
            """
        )
        conn.commit()


def _seed_tasks_db(path: Path) -> None:
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE tasks (
                id TEXT,
                summary TEXT,
                status TEXT,
                assigned_worker TEXT,
                created_at REAL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE visions (
                id TEXT,
                content TEXT,
                status TEXT,
                created_at REAL
            )
            """
        )
        conn.execute(
            """
            INSERT INTO tasks (id, summary, status, assigned_worker, created_at)
            VALUES ('task-1', 'check health', 'PENDING', 'agent-1', 456.0)
            """
        )
        conn.execute(
            """
            INSERT INTO visions (id, content, status, created_at)
            VALUES ('vision-1', 'watch operators', 'PENDING', 789.0)
            """
        )
        conn.commit()


def _patch_dashboard_dbs(
    monkeypatch,
    *,
    registry_db: Path,
    tasks_db: Path,
) -> None:
    monkeypatch.setattr(dashboard, "DB_REGISTRY", registry_db)
    monkeypatch.setattr(dashboard, "DB_TASKS", tasks_db)


def test_dashboard_health_degrades_when_backing_reads_fail(
    tmp_path: Path,
    monkeypatch,
) -> None:
    registry_db = tmp_path / "registry.db"
    tasks_db = tmp_path / "tasks.db"
    _seed_registry_db(registry_db)
    _seed_tasks_db(tasks_db)
    _patch_dashboard_dbs(monkeypatch, registry_db=registry_db, tasks_db=tasks_db)

    real_connect = dashboard.sqlite3.connect

    def _failing_connect(database, *args, **kwargs):
        if str(database) == f"file:{registry_db}?mode=ro":
            raise sqlite3.OperationalError("registry read failed")
        return real_connect(database, *args, **kwargs)

    monkeypatch.setattr(dashboard.sqlite3, "connect", _failing_connect)

    response = client.get("/dashboard/api/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["status"] != "healthy"
    assert payload["read_status"] == "degraded"
    assert payload["errors"]
    assert payload["errors"][0]["source"] == "workers"
    assert payload["errors"][0]["reason"] == "sqlite_read_failed"


def test_dashboard_workers_endpoint_surfaces_sqlite_read_failure(
    tmp_path: Path,
    monkeypatch,
) -> None:
    registry_db = tmp_path / "registry.db"
    tasks_db = tmp_path / "tasks.db"
    _seed_registry_db(registry_db)
    _seed_tasks_db(tasks_db)
    _patch_dashboard_dbs(monkeypatch, registry_db=registry_db, tasks_db=tasks_db)

    real_connect = dashboard.sqlite3.connect

    def _failing_connect(database, *args, **kwargs):
        if str(database) == f"file:{registry_db}?mode=ro":
            raise sqlite3.OperationalError("registry locked")
        return real_connect(database, *args, **kwargs)

    monkeypatch.setattr(dashboard.sqlite3, "connect", _failing_connect)

    response = client.get("/dashboard/api/workers")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "error"
    assert payload["workers"] == []
    assert payload["errors"] == [
        {
            "source": "workers",
            "database": str(registry_db),
            "reason": "sqlite_read_failed",
            "detail": "registry locked",
        }
    ]


def test_dashboard_stats_endpoint_marks_partial_read_failure_as_degraded(
    tmp_path: Path,
    monkeypatch,
) -> None:
    registry_db = tmp_path / "registry.db"
    tasks_db = tmp_path / "tasks.db"
    _seed_registry_db(registry_db)
    _seed_tasks_db(tasks_db)
    _patch_dashboard_dbs(monkeypatch, registry_db=registry_db, tasks_db=tasks_db)

    real_connect = dashboard.sqlite3.connect

    def _partial_failure_connect(database, *args, **kwargs):
        if str(database) == f"file:{registry_db}?mode=ro":
            raise sqlite3.OperationalError("registry unavailable")
        return real_connect(database, *args, **kwargs)

    monkeypatch.setattr(dashboard.sqlite3, "connect", _partial_failure_connect)

    response = client.get("/dashboard/api/stats")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["workers"]["total"] == 0
    assert payload["tasks"]["pending"] == 1
    assert payload["visions"]["total"] == 1
    assert payload["errors"]
    assert payload["errors"][0]["source"] == "workers"
    assert payload["errors"][0]["detail"] == "registry unavailable"
