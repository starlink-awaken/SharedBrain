from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: tests/unit
Summary: D-Continuity URI registrar contract tests for store/restore/sync/recover slice.
Authority: organs/D-Continuity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Continuity Uri Registrar ≡ Test
# 内涵 ≝ {Test, Continuity, Uri, Registrar}
# 外延 ≝ {e | e ∈ D-Continuity ∧ implements(e, TestContinuityUriRegistrar)}
# 功能 ⊢ {Test_Continuity, Continuity_Uri, Uri_Init}
# =============================================================================



import asyncio

from organs.D_Continuity.organs import uri_registrar
from organs.D_Continuity.organs.uri_registrar import register_continuity_routes


class _FakeRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


def _session_payload() -> dict[str, object]:
    return {
        "session_id": "sess-1",
        "device_id": "device-a",
        "twin_id": "twin-1",
        "created_at": "2026-01-01T00:00:00+00:00",
        "last_active": "2026-01-01T00:00:00+00:00",
        "version": 0,
        "context": {"mode": "voice"},
        "metadata": {"owner_id": "@Prime"},
    }


def test_register_continuity_routes_attaches_contract_handlers() -> None:
    router = _FakeRouter()
    register_continuity_routes(router)

    assert "continuity" in router.routes
    for resource in ("session/store", "session/restore", "session/sync", "session/recover"):
        assert resource in router.routes["continuity"]
        assert callable(router.routes["continuity"][resource])


def test_store_and_restore_contract_roundtrip(tmp_path) -> None:
    router = _FakeRouter()
    register_continuity_routes(router)
    store_handler = router.routes["continuity"]["session/store"]
    restore_handler = router.routes["continuity"]["session/restore"]

    store_result = asyncio.run(
        store_handler(
            "bos://continuity/session/store",
            {"session": _session_payload(), "storage_dir": str(tmp_path / "sessions")},
        )
    )

    assert store_result["status"] == "success"
    assert store_result["operation"] == "store"
    assert store_result["continuity"]["artifact_type"] == "session_state"
    assert store_result["ownership"]["ingress_surface"].endswith("organs/D_Continuity/organs/uri_registrar.py")

    restore_result = asyncio.run(
        restore_handler(
            "bos://continuity/session/restore",
            {
                "session_id": "sess-1",
                "storage_dir": str(tmp_path / "sessions"),
                "verify": True,
            },
        )
    )

    assert restore_result["status"] == "success"
    assert restore_result["operation"] == "restore"
    assert restore_result["session"]["session_id"] == "sess-1"
    assert restore_result["continuity"]["scope"] == "session"


def test_store_contract_returns_invalid_payload_for_malformed_session() -> None:
    router = _FakeRouter()
    register_continuity_routes(router)
    store_handler = router.routes["continuity"]["session/store"]

    result = asyncio.run(
        store_handler(
            "bos://continuity/session/store",
            {"session": {"session_id": "sess-1"}},
        )
    )

    assert result["status"] == "error"
    assert result["code"] == "INVALID_PAYLOAD"
    assert "invalid session payload" in result["message"]


def test_store_contract_returns_invalid_payload_for_conversion_error() -> None:
    router = _FakeRouter()
    register_continuity_routes(router)
    store_handler = router.routes["continuity"]["session/store"]

    malformed = _session_payload()
    malformed["version"] = "not-an-int"
    result = asyncio.run(
        store_handler(
            "bos://continuity/session/store",
            {"session": malformed},
        )
    )

    assert result["status"] == "error"
    assert result["code"] == "INVALID_PAYLOAD"
    assert "invalid session payload" in result["message"]


def test_store_contract_returns_store_failed_on_persistence_error(monkeypatch, tmp_path) -> None:
    def _raise_oserror(*_args, **_kwargs) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(uri_registrar.SessionStore, "save", _raise_oserror)

    router = _FakeRouter()
    register_continuity_routes(router)
    store_handler = router.routes["continuity"]["session/store"]

    result = asyncio.run(
        store_handler(
            "bos://continuity/session/store",
            {"session": _session_payload(), "storage_dir": str(tmp_path / "sessions")},
        )
    )

    assert result["status"] == "error"
    assert result["code"] == "STORE_FAILED"
    assert "failed to store session" in result["message"]
    assert result["operation"] == "store"


def test_continuity_handlers_reject_non_object_params() -> None:
    router = _FakeRouter()
    register_continuity_routes(router)

    for operation in ("session/store", "session/restore", "session/sync", "session/recover"):
        handler = router.routes["continuity"][operation]
        result = asyncio.run(handler(f"bos://continuity/{operation}", ["not", "an", "object"]))
        assert result["status"] == "error"
        assert result["code"] == "INVALID_PAYLOAD"


def test_restore_contract_returns_structured_restore_failed_for_runtime_error(monkeypatch, tmp_path) -> None:
    def _raise_oserror(*_args, **_kwargs):
        msg = "storage unavailable"
        raise OSError(msg)

    monkeypatch.setattr(uri_registrar.SessionStore, "restore", _raise_oserror)
    router = _FakeRouter()
    register_continuity_routes(router)
    restore_handler = router.routes["continuity"]["session/restore"]

    result = asyncio.run(
        restore_handler(
            "bos://continuity/session/restore",
            {"session_id": "sess-1", "storage_dir": str(tmp_path / "sessions")},
        )
    )

    assert result["status"] == "error"
    assert result["code"] == "RESTORE_FAILED"
    assert result["operation"] == "restore"


def test_recover_contract_returns_structured_recover_failed_for_runtime_error(monkeypatch, tmp_path) -> None:
    def _raise_oserror(*_args, **_kwargs):
        msg = "conflict engine unavailable"
        raise OSError(msg)

    monkeypatch.setattr(uri_registrar.SessionSync, "resolve_state_conflict", _raise_oserror)
    router = _FakeRouter()
    register_continuity_routes(router)
    recover_handler = router.routes["continuity"]["session/recover"]

    result = asyncio.run(
        recover_handler(
            "bos://continuity/session/recover",
            {
                "session_id": "sess-sync",
                "local_state": {"state": "local", "owner_id": "@Prime"},
                "remote_state": {"state": "remote", "owner_id": "@Prime"},
                "local_timestamp": "2026-03-27T10:00:00+00:00",
                "remote_timestamp": "2026-03-27T10:05:00+00:00",
                "registry_path": str(tmp_path / "registry.json"),
                "persist": False,
            },
        )
    )

    assert result["status"] == "error"
    assert result["code"] == "RECOVER_FAILED"
    assert result["operation"] == "recover"


def test_recover_contract_rejects_non_iso_timestamps() -> None:
    router = _FakeRouter()
    register_continuity_routes(router)
    recover_handler = router.routes["continuity"]["session/recover"]

    result = asyncio.run(
        recover_handler(
            "bos://continuity/session/recover",
            {
                "session_id": "sess-sync",
                "local_state": {"state": "local"},
                "remote_state": {"state": "remote"},
                "local_timestamp": "not-iso",
                "remote_timestamp": "2026-03-27T10:05:00+00:00",
            },
        )
    )

    assert result["status"] == "error"
    assert result["code"] == "INVALID_PAYLOAD"
    assert "ISO-8601" in result["message"]


def test_sync_and_recover_contract_ownership_boundaries(tmp_path) -> None:
    router = _FakeRouter()
    register_continuity_routes(router)
    sync_handler = router.routes["continuity"]["session/sync"]
    recover_handler = router.routes["continuity"]["session/recover"]

    sync_result = asyncio.run(
        sync_handler(
            "bos://continuity/session/sync",
            {
                "state": {
                    "session_id": "sess-sync",
                    "owner_id": "@Prime",
                    "device_id": "device-a",
                    "twin_id": "twin-1",
                    "state": "active",
                },
                "registry_path": str(tmp_path / "registry.json"),
                "persist": True,
            },
        )
    )

    assert sync_result["status"] == "success"
    assert sync_result["operation"] == "sync"
    assert sync_result["continuity"]["artifact_type"] == "session_sync_state"
    assert sync_result["ownership"]["truth_owner"].endswith("organs/D_Continuity/organs/session/session_sync.py")

    recover_result = asyncio.run(
        recover_handler(
            "bos://continuity/session/recover",
            {
                "session_id": "sess-sync",
                "local_state": {"state": "local", "device_id": "device-a", "owner_id": "@Prime"},
                "remote_state": {"state": "remote", "device_id": "device-b", "owner_id": "@Prime"},
                "local_timestamp": "2026-03-27T10:00:00+00:00",
                "remote_timestamp": "2026-03-27T10:05:00+00:00",
                "use_conflict_resolver": False,
                "persist": False,
            },
        )
    )

    assert recover_result["status"] == "success"
    assert recover_result["operation"] == "recover"
    assert recover_result["continuity"]["artifact_type"] == "session_sync_resolution"
    assert recover_result["continuity"]["status"] == "degraded"
    assert recover_result["continuity"]["requires_review"] is True


def test_sync_contract_sanitizes_session_id_for_persisted_state_path(tmp_path) -> None:
    router = _FakeRouter()
    register_continuity_routes(router)
    sync_handler = router.routes["continuity"]["session/sync"]

    result = asyncio.run(
        sync_handler(
            "bos://continuity/session/sync",
            {
                "state": {
                    "session_id": "../sess/unsafe",
                    "owner_id": "@Prime",
                    "state": "active",
                },
                "registry_path": str(tmp_path / "registry.json"),
                "persist": True,
            },
        )
    )

    assert result["status"] == "success"
    expected_file = tmp_path / ".session____sess_unsafe.json"
    assert expected_file.exists()
