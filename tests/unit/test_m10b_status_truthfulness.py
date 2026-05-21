from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
Summary: Truthfulness tests for bos status test inventory reporting.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10b Status Truthfulness ≡ Test
# 内涵 ≝ {Test, M10b, Status, Truthfulness}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10bStatusTruthfulness)}
# 功能 ⊢ {Test_M10b, M10b_Status, Status_Init}
# =============================================================================



def test_collect_system_status_reports_unverified_test_inventory() -> None:
    from bin.bos_cli.status import PROJECT_ROOT, collect_system_status

    data = collect_system_status()

    expected_files = sum(1 for _ in (PROJECT_ROOT / "tests").rglob("test_*.py"))

    assert data["tests_status"] == "unverified"
    assert data["tests_discovered"] == expected_files
    assert data["tests_discovered"] < 2000


def test_status_text_does_not_claim_passing_tests_when_not_executed(capsys) -> None:
    from bin.bos_cli.status import _render_status_text

    _render_status_text(
        {
            "health": "DEGRADED",
            "domains_active": 1,
            "domains_total": 10,
            "uptime": "running",
            "tests_status": "unverified",
            "tests_discovered": 448,
            "domains": [],
            "alerts": {"active": 0, "subsystem_available": False},
            "workers": {"count": 0, "subsystem_available": False},
            "evolution": {"available": False},
        }
    )

    out = capsys.readouterr().out

    assert "passing" not in out
    assert "unverified" in out
    assert "448" in out


def test_collect_system_status_avoids_db_backed_probe_initialization(monkeypatch) -> None:
    import builtins

    from bin.bos_cli import status as status_module

    guarded_imports = {
        "organs.D_Governance.organs.evolution_metrics": 0,
        "organs.D_Monitoring.organs.alert_router": 0,
        "organs.D_Monitoring.organs.metrics_collector": 0,
    }
    original_import = builtins.__import__

    def guarded_import(
        name: str,
        globals: dict | None = None,
        locals: dict | None = None,
        fromlist: tuple[str, ...] = (),
        level: int = 0,
    ) -> object:
        if name in guarded_imports:
            guarded_imports[name] += 1
            raise AssertionError(f"status probe should remain passive: attempted import of {name}")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", guarded_import)

    status_module.collect_system_status()

    assert guarded_imports == {
        "organs.D_Governance.organs.evolution_metrics": 0,
        "organs.D_Monitoring.organs.alert_router": 0,
        "organs.D_Monitoring.organs.metrics_collector": 0,
    }


def test_collect_system_status_reports_current_mcp_port() -> None:
    from bin.bos_cli.status import collect_system_status

    data = collect_system_status()

    assert data["ports"]["mcp"]["port"] == 7421


def test_collect_system_status_degrades_when_daemon_is_offline(monkeypatch) -> None:
    from bin.bos_cli import status as status_module
    from organs.D_Monitoring.organs import system_status as system_status_module

    monkeypatch.setattr(
        system_status_module, "_probe_daemon_health", lambda: {"online": False, "data": {}}
    )
    monkeypatch.setattr(
        system_status_module,
        "_probe_federation",
        lambda: (_ for _ in ()).throw(AssertionError("federation probe should be skipped")),
    )
    monkeypatch.setattr(
        system_status_module,
        "_probe_ports",
        lambda: {7420: False, 7421: False, 8080: False},
    )
    monkeypatch.setattr(
        system_status_module,
        "_compute_domain_maturity",
        lambda: {
            "D-Execution": {"maturity_pct": 100, "phase": "10A", "note": "ok"},
            "D-Memory": {"maturity_pct": 100, "phase": "10A", "note": "ok"},
        },
    )
    monkeypatch.setattr(system_status_module, "_count_configured_domains", lambda: 2)

    data = status_module.collect_system_status()

    assert data["daemon_online"] is False
    assert data["health"] == "DEGRADED"
    assert data["federation"]["online"] is False
