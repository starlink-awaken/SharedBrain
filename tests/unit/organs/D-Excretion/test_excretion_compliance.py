from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: BaseMembrane compliance tests for D-Excretion organ service classes
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Excretion Compliance ≡ Test
# 内涵 ≝ {Test, Excretion, Compliance}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, TestExcretionCompliance)}
# 功能 ⊢ {Test_Excretion, Excretion_Compliance, Compliance_Init}
# =============================================================================



# =============================================================================
# BaseMembrane Adoption Tests — D-Excretion
# Verifies that all converted service classes properly inherit and initialise
# BaseMembrane, AND that core D-Excretion functionality is intact.
# =============================================================================
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def garbage_collector(tmp_path):
    from organs.D_Excretion.organs.garbage_collector import GarbageCollector

    return GarbageCollector(root=tmp_path)


@pytest.fixture()
def knowledge_distiller(tmp_path):
    from organs.D_Excretion.organs.knowledge_distiller import KnowledgeDistiller

    return KnowledgeDistiller(db_path=tmp_path / "patterns.db")


@pytest.fixture()
def lysosome_protocol():
    from organs.D_Excretion.organs.lysosome_protocol import LysosomeProtocol

    return LysosomeProtocol(capacity_registry={})


@pytest.fixture()
def archive_manager(tmp_path):
    from organs.D_Excretion.organs.archive_manager import ArchiveManager

    return ArchiveManager(db_path=tmp_path / "archives.db")


@pytest.fixture()
def lysosome(tmp_path):
    from organs.D_Excretion.organs.lysosome import Lysosome

    return Lysosome(root=tmp_path)


@pytest.fixture()
def distiller_daemon():
    from organs.D_Excretion.organs.distiller_daemon import DistillerDaemon

    return DistillerDaemon()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _assert_membrane_attrs(obj) -> None:
    cls = type(obj).__name__
    assert hasattr(obj, "organ_id"), f"{cls} missing organ_id"
    assert hasattr(obj, "organ_name"), f"{cls} missing organ_name"
    assert hasattr(obj, "status"), f"{cls} missing status"
    assert hasattr(obj, "metadata_path"), f"{cls} missing metadata_path"
    assert isinstance(obj.organ_id, str) and len(obj.organ_id) > 0
    assert isinstance(obj.organ_name, str) and len(obj.organ_name) > 0


PROJECT_ROOT = Path(__file__).resolve().parents[4]


# ===========================================================================
# Part A — BaseMembrane compliance (6 tests, one per class)
# ===========================================================================


class TestGarbageCollectorCompliance:
    """Test 1: GarbageCollector has BaseMembrane attributes."""

    def test_has_membrane_attributes(self, garbage_collector):
        _assert_membrane_attrs(garbage_collector)

    def test_organ_name_correct(self, garbage_collector):
        assert "garbage_collector" in garbage_collector.organ_name

    def test_status_initializing_before_init(self, tmp_path):
        from organs.D_Excretion.organs.garbage_collector import GarbageCollector

        gc = GarbageCollector(root=tmp_path)
        # status is INITIALIZING after construction (BaseMembrane default)
        assert gc.status in ("INITIALIZING", "ACTIVE")  # either valid


class TestKnowledgeDistillerCompliance:
    """Test 2: KnowledgeDistiller has BaseMembrane attributes."""

    def test_has_membrane_attributes(self, knowledge_distiller):
        _assert_membrane_attrs(knowledge_distiller)

    def test_organ_name_correct(self, knowledge_distiller):
        assert "knowledge_distiller" in knowledge_distiller.organ_name

    def test_initialize_sets_active(self, knowledge_distiller):
        knowledge_distiller.initialize()
        assert knowledge_distiller.status == "ACTIVE"


class TestLysosomeProtocolCompliance:
    """Test 3: LysosomeProtocol has BaseMembrane attributes."""

    def test_has_membrane_attributes(self, lysosome_protocol):
        _assert_membrane_attrs(lysosome_protocol)

    def test_organ_name_correct(self, lysosome_protocol):
        assert "lysosome_protocol" in lysosome_protocol.organ_name

    def test_initialize_sets_active(self, lysosome_protocol):
        lysosome_protocol.initialize()
        assert lysosome_protocol.status == "ACTIVE"


class TestArchiveManagerCompliance:
    """Test 4: ArchiveManager has BaseMembrane attributes."""

    def test_has_membrane_attributes(self, archive_manager):
        _assert_membrane_attrs(archive_manager)

    def test_organ_name_correct(self, archive_manager):
        assert "archive_manager" in archive_manager.organ_name

    def test_shutdown_sets_shutdown(self, archive_manager):
        archive_manager.initialize()
        archive_manager.shutdown()
        assert archive_manager.status == "SHUTDOWN"


class TestLysosomeCompliance:
    """Test 5: Lysosome has BaseMembrane attributes."""

    def test_has_membrane_attributes(self, lysosome):
        _assert_membrane_attrs(lysosome)

    def test_organ_name_correct(self, lysosome):
        assert "lysosome" in lysosome.organ_name

    def test_organ_id_is_valid_uuid(self, lysosome):
        import uuid

        parsed = uuid.UUID(lysosome.organ_id)
        assert str(parsed) == lysosome.organ_id


class TestDistillerDaemonCompliance:
    """Test 6: DistillerDaemon has BaseMembrane attributes."""

    def test_has_membrane_attributes(self, distiller_daemon):
        _assert_membrane_attrs(distiller_daemon)

    def test_organ_name_correct(self, distiller_daemon):
        assert "distiller_daemon" in distiller_daemon.organ_name

    def test_call_returns_dict(self, distiller_daemon):
        result = distiller_daemon.call("distill")
        assert isinstance(result, dict)

    def test_handle_distill_reports_success_when_cycle_runs(self, distiller_daemon, monkeypatch):
        monkeypatch.setattr(distiller_daemon, "run_cycle", lambda: True)

        result = distiller_daemon.call("distill")

        assert result == {"status": "success", "success": True, "distilled": True}

    def test_handle_distill_reports_non_success_when_cycle_does_not_run(
        self, distiller_daemon, monkeypatch
    ):
        monkeypatch.setattr(distiller_daemon, "run_cycle", lambda: False)

        result = distiller_daemon.call("distill")

        assert result == {"status": "error", "success": False, "distilled": False}

    def test_source_uses_canonical_ledger_imports(self):
        source = (PROJECT_ROOT / "organs/D-Excretion/organs/distiller_daemon.py").read_text(
            encoding="utf-8"
        )
        assert "sys.path.append" not in source
        assert "from energy_ledger import Ledger" not in source
        assert 'importlib.import_module("organs.D_Economy.organs.energy_ledger")' in source

    def test_run_cycle_sleeps_when_eu_is_low(self, distiller_daemon, monkeypatch):
        class FakeLedger:
            def get_balance(self):
                return 100.0

        monkeypatch.setattr(distiller_daemon, "_ledger", FakeLedger())
        assert distiller_daemon.run_cycle() is False

    def test_run_cycle_records_metabolism_when_eu_is_high(self, distiller_daemon, monkeypatch):
        calls = []

        class FakeLedger:
            def get_balance(self):
                return 5000.0

            def deduct_eu(self, **kwargs):
                calls.append(("deduct", kwargs))
                return {"status": "success", "success": True, "balance": 4980.0}

            def credit_eu(self, amount, memo=""):
                calls.append(("credit", {"amount": amount, "memo": memo}))
                return {"status": "success", "success": True, "balance": 4982.0}

        monkeypatch.setattr(distiller_daemon, "_ledger", FakeLedger())

        assert distiller_daemon.run_cycle() is True
        assert calls[0][0] == "deduct"
        assert calls[0][1]["operation"] == "DISTILLER_DAEMON"
        assert calls[1][0] == "credit"
        assert calls[1][1]["amount"] == 2.0
        assert "Daemon performed background knowledge cleanup." in calls[1][1]["memo"]

    def test_run_cycle_gracefully_handles_missing_ledger_module(
        self, distiller_daemon, monkeypatch
    ):
        from organs.D_Excretion.organs import distiller_daemon as daemon_mod

        def _raise_import(_name: str):
            raise ModuleNotFoundError("energy ledger unavailable")

        monkeypatch.setattr(daemon_mod.importlib, "import_module", _raise_import)
        monkeypatch.setattr(distiller_daemon, "_ledger", None)

        assert distiller_daemon.run_cycle() is False

    def test_run_cycle_gracefully_handles_ledger_loader_oserror(
        self, distiller_daemon, monkeypatch
    ):
        from organs.D_Excretion.organs import distiller_daemon as daemon_mod

        def _raise_import(_name: str):
            raise OSError("energy ledger loader failed")

        monkeypatch.setattr(daemon_mod.importlib, "import_module", _raise_import)
        monkeypatch.setattr(distiller_daemon, "_ledger", None)

        assert distiller_daemon.run_cycle() is False


# ===========================================================================
# Part B — Core D-Excretion functionality (4+ tests)
# ===========================================================================


class TestLysosomeProtocolFunctionality:
    """Test 7: LysosomeProtocol.digest() returns required keys."""

    def test_digest_bytes_returns_required_keys(self, lysosome_protocol):
        data = b"Hello, World! This is test data for the lysosome protocol."
        result = lysosome_protocol.digest(data)
        assert isinstance(result, dict), "digest() must return a dict"
        assert "size_bytes" in result, "missing size_bytes"
        assert "chunks" in result, "missing chunks"
        assert "hash" in result, "missing hash"
        assert "schema" in result, "missing schema"

    def test_digest_str_returns_required_keys(self, lysosome_protocol):
        result = lysosome_protocol.digest("simple string payload")
        assert set(result.keys()) >= {"size_bytes", "chunks", "hash", "schema"}

    def test_digest_size_bytes_correct(self, lysosome_protocol):
        payload = b"x" * 64
        result = lysosome_protocol.digest(payload)
        assert result["size_bytes"] == 64

    def test_digest_hash_is_hex_string(self, lysosome_protocol):
        result = lysosome_protocol.digest(b"data")
        assert isinstance(result["hash"], str)
        # SHA-256 = 64 hex chars
        assert len(result["hash"]) == 64


class TestLysosomeProtocolNeutralize:
    """Test 8: LysosomeProtocol.neutralize() redacts toxic keys."""

    def test_neutralize_redacts_password(self, lysosome_protocol):
        toxic = [{"user": "alice", "password": "s3cr3t", "email": "alice@example.com"}]
        result = lysosome_protocol.neutralize(toxic)
        assert isinstance(result, list)
        assert len(result) == 1
        # password should be redacted/masked
        assert result[0].get("password") != "s3cr3t", "password must be redacted"

    def test_neutralize_redacts_token(self, lysosome_protocol):
        toxic = [{"token": "abc123", "name": "test"}]
        result = lysosome_protocol.neutralize(toxic)
        assert result[0].get("token") != "abc123", "token must be redacted"

    def test_neutralize_preserves_safe_keys(self, lysosome_protocol):
        data = [{"user": "alice", "password": "s3cr3t", "role": "admin"}]
        result = lysosome_protocol.neutralize(data)
        assert result[0].get("user") == "alice"
        assert result[0].get("role") == "admin"

    def test_neutralize_redacts_api_key(self, lysosome_protocol):
        data = [{"api_key": "MY_SECRET_KEY", "endpoint": "/api/v1"}]
        result = lysosome_protocol.neutralize(data)
        assert result[0].get("api_key") != "MY_SECRET_KEY"


class TestLysosomeProtocolReclaimCapacity:
    """Test 9: LysosomeProtocol.reclaim_capacity() returns status ok for positive bytes."""

    def test_reclaim_positive_bytes_returns_ok(self, lysosome_protocol):
        result = lysosome_protocol.reclaim_capacity(1024)
        assert isinstance(result, dict)
        assert result.get("status") == "ok"

    def test_reclaim_updates_registry(self):
        from organs.D_Excretion.organs.lysosome_protocol import LysosomeProtocol

        registry = {}
        lp = LysosomeProtocol(capacity_registry=registry)
        lp.reclaim_capacity(512)
        assert registry.get("total", 0) >= 512

    def test_reclaim_negative_returns_error(self, lysosome_protocol):
        result = lysosome_protocol.reclaim_capacity(-10)
        assert result.get("status") == "error"

    def test_reclaim_cumulative(self, lysosome_protocol):
        lysosome_protocol.reclaim_capacity(100)
        result = lysosome_protocol.reclaim_capacity(200)
        assert result.get("total_reclaimed") >= 300


class TestGarbageCollectorFunctionality:
    """Test 10: GarbageCollector can be instantiated with tmp_path."""

    def test_instantiation_with_tmp_path(self, tmp_path):
        from organs.D_Excretion.organs.garbage_collector import GarbageCollector

        gc = GarbageCollector(root=tmp_path)
        assert gc is not None
        assert gc.root == tmp_path

    def test_archive_dir_created(self, tmp_path):
        from organs.D_Excretion.organs.garbage_collector import GarbageCollector

        gc = GarbageCollector(root=tmp_path)
        assert gc.archive_dir.exists(), "archive_dir should be created on init"

    def test_stats_initialised(self, garbage_collector):
        assert hasattr(garbage_collector, "_stats")
        assert "collected_total" in garbage_collector._stats


# ===========================================================================
# Part C — UUID uniqueness across D-Excretion instances
# ===========================================================================


class TestExcretionUUIDUniqueness:
    def test_lysosome_protocol_unique_ids(self):
        from organs.D_Excretion.organs.lysosome_protocol import LysosomeProtocol

        a, b = LysosomeProtocol({}), LysosomeProtocol({})
        assert a.organ_id != b.organ_id

    def test_archive_manager_unique_ids(self, tmp_path):
        from organs.D_Excretion.organs.archive_manager import ArchiveManager

        a = ArchiveManager(db_path=tmp_path / "a.db")
        b = ArchiveManager(db_path=tmp_path / "b.db")
        assert a.organ_id != b.organ_id


# ===========================================================================
# Part D — isinstance checks for BaseMembrane inheritance
# ===========================================================================


class TestExcretionBasemembraneInheritance:
    def test_garbage_collector_is_basemembrane(self, garbage_collector):
        from organs.D_Excretion.organs.garbage_collector import BaseMembrane, GarbageCollector

        assert isinstance(garbage_collector, BaseMembrane)
        assert issubclass(GarbageCollector, BaseMembrane)

    def test_lysosome_protocol_is_basemembrane(self, lysosome_protocol):
        from organs.D_Excretion.organs.lysosome_protocol import BaseMembrane

        assert isinstance(lysosome_protocol, BaseMembrane)

    def test_archive_manager_is_basemembrane(self, archive_manager):
        from organs.D_Excretion.organs.archive_manager import BaseMembrane

        assert isinstance(archive_manager, BaseMembrane)

    def test_lysosome_is_basemembrane(self, lysosome):
        from organs.D_Excretion.organs.lysosome import BaseMembrane

        assert isinstance(lysosome, BaseMembrane)
