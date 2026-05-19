from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: tests/unit
Summary: D-Memory URI registrar regression tests.
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Memory Uri Registrar ≡ Test
# 内涵 ≝ {Test, Memory, Uri, Registrar}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryUriRegistrar)}
# 功能 ⊢ {Test_Memory, Memory_Uri, Uri_Init}
# =============================================================================



import pytest

from organs.D_Memory.organs.uri_registrar import register_memory_routes


class _FakeRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


def test_register_memory_routes_attaches_expected_handlers() -> None:
    router = _FakeRouter()

    register_memory_routes(router)

    assert "memory" in router.routes
    for resource in (
        "gateway",
        "workspace",
        "fact",
        "write",
        "query",
        "forget",
        "resolve",
        "export",
        "transfer",
        "archive",
        "restore",
    ):
        assert resource in router.routes["memory"]
        assert callable(router.routes["memory"][resource])


@pytest.mark.asyncio
async def test_memory_legacy_export_handler_returns_auditable_record() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    handler = router.routes["memory"]["export"]

    result = await handler(
        "bos://memory/export",
        {
            "user_id": "user-1",
            "category": "knowledge",
            "format": "markdown",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["format"] == "markdown"
    assert result["data"]["content"]["user_id"] == "user-1"
    assert result["data"]["content"]["category"] == "knowledge"
    assert result["policy"]["owner_domain"] == "D-Memory"
    assert result["policy"]["requested_blast_radius"] == "node"
    assert result["audit"]["artifact_type"] == "MemoryExportRecord"
    assert result["audit"]["reversible"] is True


@pytest.mark.asyncio
async def test_memory_legacy_transfer_handler_requires_governance_for_family_apply() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    handler = router.routes["memory"]["transfer"]

    created = await handler(
        "bos://memory/transfer",
        {
            "action": "create",
            "source_user_id": "source-user",
            "contents": {"memories": [{"memory_id": "m-1"}]},
        },
    )
    blocked = await handler(
        "bos://memory/transfer",
        {
            "action": "apply",
            "package_id": created["data"]["package_id"],
            "target_user_id": "target-user",
            "blast_radius": "family",
        },
    )
    allowed = await handler(
        "bos://memory/transfer",
        {
            "action": "apply",
            "package_id": created["data"]["package_id"],
            "target_user_id": "target-user",
            "blast_radius": "family",
            "governed": True,
        },
    )

    assert created["status"] == "success"
    assert blocked["status"] == "error"
    assert blocked["code"] == "GOVERNANCE_REQUIRED"
    assert allowed["status"] == "success"
    assert allowed["data"]["target_user_id"] == "target-user"
    assert allowed["policy"]["requested_blast_radius"] == "family"


@pytest.mark.asyncio
async def test_memory_legacy_export_handler_returns_approval_required_for_cluster_scope() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    handler = router.routes["memory"]["export"]

    result = await handler(
        "bos://memory/export",
        {
            "user_id": "user-1",
            "category": "knowledge",
            "format": "markdown",
            "blast_radius": "cluster",
        },
    )

    assert result["status"] == "approval_required"
    assert result["approval_type"] == "legacy_continuity"
    assert result["governance_scope"] == "cluster"
    assert result["blast_radius"] == "cluster"
    assert result["requested_by"] == "memory:legacy-continuity"
    assert result["summary"] == "Approval required for export on cluster-scope legacy continuity"
    assert result["required_fields"] == ["approval_receipt"]
    assert result["ownership"]["truth_owner"].endswith("voting/approval_router.py")
    assert result["ownership"]["ingress_surface"].endswith("organs/D-Memory/organs/uri_registrar.py")


@pytest.mark.asyncio
async def test_memory_legacy_export_handler_accepts_cluster_receipt() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    handler = router.routes["memory"]["export"]

    result = await handler(
        "bos://memory/export",
        {
            "user_id": "user-1",
            "category": "knowledge",
            "format": "markdown",
            "blast_radius": "cluster",
            "approval_receipt": "decision-1",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["format"] == "markdown"
    assert result["policy"]["requested_blast_radius"] == "cluster"
    assert result["policy"]["governed"] is True


@pytest.mark.asyncio
async def test_memory_legacy_transfer_create_handler_returns_approval_required_for_cluster_scope() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    handler = router.routes["memory"]["transfer"]

    result = await handler(
        "bos://memory/transfer",
        {
            "action": "create",
            "source_user_id": "source-user",
            "contents": {"memories": [{"memory_id": "m-1"}]},
            "blast_radius": "cluster",
        },
    )

    assert result["status"] == "approval_required"
    assert result["requested_by"] == "memory:legacy-continuity"
    assert result["summary"] == (
        "Approval required for transfer package creation on cluster-scope legacy continuity"
    )
    assert result["approval_type"] == "legacy_continuity"
    assert result["required_fields"] == ["approval_receipt"]


@pytest.mark.asyncio
async def test_memory_legacy_transfer_create_handler_accepts_cluster_receipt() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    handler = router.routes["memory"]["transfer"]

    result = await handler(
        "bos://memory/transfer",
        {
            "action": "create",
            "source_user_id": "source-user",
            "contents": {"memories": [{"memory_id": "m-1"}]},
            "blast_radius": "cluster",
            "approval_receipt": "decision-1",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["source_user_id"] == "source-user"
    assert result["policy"]["requested_blast_radius"] == "cluster"
    assert result["policy"]["governed"] is True


@pytest.mark.asyncio
async def test_memory_legacy_transfer_handler_rejects_credential_packages() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    handler = router.routes["memory"]["transfer"]

    result = await handler(
        "bos://memory/transfer",
        {
            "action": "create",
            "source_user_id": "source-user",
            "contents": {
                "memories": [{"memory_id": "m-1"}],
                "credentials": {"password": "secret"},
            },
        },
    )

    assert result["status"] == "error"
    assert result["code"] == "CREDENTIAL_TRANSFER_FORBIDDEN"


@pytest.mark.asyncio
async def test_memory_legacy_archive_and_restore_handlers_gate_family_scope() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    archive_handler = router.routes["memory"]["archive"]
    restore_handler = router.routes["memory"]["restore"]

    archived = await archive_handler(
        "bos://memory/archive",
        {
            "memory_id": "memory-1",
            "replication_factor": 5,
        },
    )
    blocked = await restore_handler(
        "bos://memory/restore",
        {
            "archive_id": archived["data"]["archive_id"],
            "blast_radius": "family",
        },
    )
    restored = await restore_handler(
        "bos://memory/restore",
        {
            "archive_id": archived["data"]["archive_id"],
            "blast_radius": "family",
            "governed": True,
        },
    )

    assert archived["status"] == "success"
    assert archived["data"]["replication_factor"] == 5
    assert archived["audit"]["artifact_type"] == "EternalArchive"
    assert blocked["status"] == "error"
    assert blocked["code"] == "GOVERNANCE_REQUIRED"
    assert restored["status"] == "success"
    assert restored["data"]["memory_id"] == "memory-1"
    assert restored["policy"]["requested_blast_radius"] == "family"


@pytest.mark.asyncio
async def test_memory_legacy_archive_handler_returns_approval_required_for_cluster_scope() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    archive_handler = router.routes["memory"]["archive"]

    result = await archive_handler(
        "bos://memory/archive",
        {
            "memory_id": "memory-1",
            "replication_factor": 5,
            "blast_radius": "cluster",
        },
    )

    assert result["status"] == "approval_required"
    assert result["requested_by"] == "memory:legacy-continuity"
    assert result["summary"] == "Approval required for archive creation on cluster-scope legacy continuity"
    assert result["approval_type"] == "legacy_continuity"
    assert result["required_fields"] == ["approval_receipt"]


@pytest.mark.asyncio
async def test_memory_legacy_archive_handler_accepts_cluster_receipt() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    archive_handler = router.routes["memory"]["archive"]

    result = await archive_handler(
        "bos://memory/archive",
        {
            "memory_id": "memory-1",
            "replication_factor": 5,
            "blast_radius": "cluster",
            "approval_receipt": "decision-1",
        },
    )

    assert result["status"] == "success"
    assert result["data"]["replication_factor"] == 5
    assert result["policy"]["requested_blast_radius"] == "cluster"
    assert result["policy"]["governed"] is True


@pytest.mark.asyncio
async def test_memory_legacy_restore_handler_accepts_cluster_receipt() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    archive_handler = router.routes["memory"]["archive"]
    restore_handler = router.routes["memory"]["restore"]

    archived = await archive_handler(
        "bos://memory/archive",
        {
            "memory_id": "memory-1",
            "replication_factor": 5,
        },
    )
    restored = await restore_handler(
        "bos://memory/restore",
        {
            "archive_id": archived["data"]["archive_id"],
            "blast_radius": "cluster",
            "approval_receipt": "decision-1",
        },
    )

    assert archived["status"] == "success"
    assert restored["status"] == "success"
    assert restored["data"]["memory_id"] == "memory-1"
    assert restored["policy"]["requested_blast_radius"] == "cluster"
    assert restored["policy"]["governed"] is True


@pytest.mark.asyncio
async def test_memory_legacy_restore_handler_does_not_bypass_cluster_receipt_with_explicit_approval() -> None:
    router = _FakeRouter()

    register_memory_routes(router)
    archive_handler = router.routes["memory"]["archive"]
    restore_handler = router.routes["memory"]["restore"]

    archived = await archive_handler(
        "bos://memory/archive",
        {
            "memory_id": "memory-1",
            "replication_factor": 5,
        },
    )
    blocked = await restore_handler(
        "bos://memory/restore",
        {
            "archive_id": archived["data"]["archive_id"],
            "blast_radius": "cluster",
            "explicit_approval": True,
        },
    )

    assert archived["status"] == "success"
    assert blocked["status"] == "approval_required"
    assert blocked["required_fields"] == ["approval_receipt"]
