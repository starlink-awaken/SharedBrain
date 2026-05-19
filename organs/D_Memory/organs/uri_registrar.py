from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: D-Memory owned BOS-URI registration seam for URIRouter memory routes.
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Uri Registrar ≡ Module
# 内涵 ≝ {Uri, Registrar}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, UriRegistrar)}
# 功能 ⊢ {Uri_Registrar, Init_Uri, Validate_Registrar}
# =============================================================================



import importlib
import inspect
import logging
import uuid
from dataclasses import asdict, is_dataclass

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_memory_routes(router: object) -> None:
    """Attach D-Memory-owned BOS-URI handlers to a router-like object."""

    legacy_exporter: object | None = None
    legacy_transfer: object | None = None
    legacy_persistence: object | None = None

    def _serialize_model(model: object) -> dict[str, object]:
        if is_dataclass(model):
            return asdict(model)
        if isinstance(model, dict):
            return dict(model)
        return dict(vars(model))

    def _legacy_audit(*, artifact_type: str, operation: str, reversible: bool) -> dict[str, object]:
        return {
            "artifact_type": artifact_type,
            "operation": operation,
            "reversible": reversible,
        }

    def _legacy_approval_ownership() -> dict[str, str]:
        return {
            "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
            "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
            "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
        }

    def _legacy_operation_summary(operation: str) -> str:
        return {
            "export": "export",
            "transfer_create": "transfer package creation",
            "transfer_apply": "transfer package application",
            "archive": "archive creation",
            "restore": "restore",
        }.get(operation, operation.replace("_", " "))

    def _legacy_policy(
        params: dict[str, object] | None,
        *,
        operation: str,
        allow_family: bool,
    ) -> tuple[dict[str, object] | None, dict[str, object] | None]:
        payload = params or {}
        blast_radius = str(payload.get("blast_radius", "node"))
        governed = bool(payload.get("governed", False))
        approval_receipt = payload.get("approval_receipt")
        has_receipt = isinstance(approval_receipt, str) and bool(approval_receipt.strip())

        if blast_radius not in {"node", "family", "cluster"}:
            return None, {
                "status": "error",
                "code": "INVALID_BLAST_RADIUS",
                "message": f"Unsupported blast radius: {blast_radius}",
            }
        if blast_radius == "cluster":
            if not has_receipt:
                return None, {
                    "status": "approval_required",
                    "proposal_id": f"memory-legacy-{uuid.uuid4().hex[:12]}",
                    "requested_by": "memory:legacy-continuity",
                    "summary": "Approval required for "
                    f"{_legacy_operation_summary(operation)} on {blast_radius}-scope legacy continuity",
                    "approval_type": "legacy_continuity",
                    "governance_scope": "cluster",
                    "blast_radius": "cluster",
                    "required_fields": ["approval_receipt"],
                    "ownership": _legacy_approval_ownership(),
                }
            governed = True
        if blast_radius == "family" and not allow_family:
            return None, {
                "status": "error",
                "code": "UNSUPPORTED_BLAST_RADIUS",
                "message": "family blast radius is only supported for governed transfer/restore",
            }
        if blast_radius == "family" and not governed:
            return None, {
                "status": "error",
                "code": "GOVERNANCE_REQUIRED",
                "message": "family blast radius requires governed transfer/restore",
            }

        return (
            {
                "owner_domain": "D-Memory",
                "operation": operation,
                "default_blast_radius": "node",
                "requested_blast_radius": blast_radius,
                "credential_transfer_allowed": False,
                "governed": governed,
            },
            None,
        )

    def _get_legacy_exporter() -> object:
        nonlocal legacy_exporter
        if legacy_exporter is None:
            mod = importlib.import_module("organs.D_Memory.organs.legacy_keeper")
            legacy_exporter = mod.MemoryExporter()
        return legacy_exporter

    def _get_legacy_transfer() -> object:
        nonlocal legacy_transfer
        if legacy_transfer is None:
            mod = importlib.import_module("organs.D_Memory.organs.legacy_keeper")
            legacy_transfer = mod.IdentityTransfer()
        return legacy_transfer

    def _get_legacy_persistence() -> object:
        nonlocal legacy_persistence
        if legacy_persistence is None:
            mod = importlib.import_module("organs.D_Memory.organs.legacy_keeper")
            legacy_persistence = mod.EternalPersistence()
        return legacy_persistence

    async def _memory_gateway_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        try:
            mod = importlib.import_module("organs.D_Memory.organs.memory_gateway")
            gw = getattr(mod, "global_memory_gateway", None)
            if gw is None:
                return {"status": "error", "message": "D-Memory gateway unavailable"}

            parsed = BOSUri.parse(uri)
            action = parsed.action or "default"
            if action == "read" and params:
                return {
                    "status": "ok",
                    "data": gw.read_memory(
                        params.get("uri", uri),
                        params.get("token", ""),
                    ),
                }
            if action in ("write", "default") and params:
                mem_id = gw.write_memory(
                    params.get("uri", uri),
                    params.get("token", ""),
                    params.get("content", ""),
                )
                return {"status": "ok", "id": mem_id}
            return {
                "status": "error",
                "message": f"memory/{action}: unrecognized action",
                "code": "UNKNOWN_ACTION",
            }
        except (ImportError, AttributeError, RuntimeError) as exc:
            return {"status": "error", "message": f"D-Memory stub error: {exc}"}

    async def _memory_workspace_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        try:
            hm_mod = importlib.import_module("organs.D_Memory.organs.holo_memory")
            memory = hm_mod.HoloMemory()
            action = (params or {}).get("action") or BOSUri.parse(uri).action or "write"
            if action == "write" and params:
                memory.write(
                    key=params.get("key", uri),
                    value=params.get("value", ""),
                    sacred=params.get("sacred", False),
                )
                if params.get("consolidate"):
                    memory.consolidate(params.get("key", uri))
                return {"status": "ok", "key": params.get("key", uri)}
            return {
                "status": "error",
                "message": f"memory/workspace/{action}: unrecognized action",
                "code": "UNKNOWN_ACTION",
            }
        except (ImportError, AttributeError, RuntimeError) as exc:
            return {"status": "error", "message": f"D-Memory workspace stub error: {exc}"}

    async def _fact_graph_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        try:
            fact_graph = importlib.import_module("organs.D_Memory.organs.fact_graph")
            graph = fact_graph.get_fact_graph()
            parsed = BOSUri.parse(uri)
            if parsed.action == "query":
                return await graph.federated_query(params or {})
            if parsed.action == "digest":
                return graph.get_knowledge_digest()
            if parsed.action == "diff":
                return graph.get_diff(params or {})
            if parsed.action == "sync":
                return graph.apply_sync(params or {})
            if parsed.action == "sync_trigger":
                mod = importlib.import_module("organs.D_Memory.organs.knowledge_sync")
                return await mod.global_sync.perform_lazy_sync()
            if parsed.action == "write" and params:
                # Handle stimulated sync or direct write
                sub = params.get("sub")
                pred = params.get("pred")
                obj = params.get("obj")
                if sub and pred and obj:
                    return graph.add_fact(sub, pred, obj, params.get("metadata"))
            return {"status": "error", "message": f"Unknown fact action: {parsed.action}"}
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"D-Memory fact stub error: {exc}"}

    async def _memory_unified_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        try:
            controller = importlib.import_module("organs.D_Memory.organs.main_controller")
            memory_ctrl = controller.ctrl
            parsed = BOSUri.parse(uri)
            action = parsed.resource
            result = memory_ctrl.call(action, params or {})
            return await result if inspect.isawaitable(result) else result
        except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
            return {"status": "error", "message": f"D-Memory unified handler error: {exc}"}

    async def _memory_legacy_export_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        try:
            legacy_mod = importlib.import_module("organs.D_Memory.organs.legacy_keeper")
        except (ImportError, AttributeError) as exc:
            return {"status": "error", "message": f"D-Memory legacy export unavailable: {exc}"}

        policy, error = _legacy_policy(params, operation="export", allow_family=False)
        if error is not None:
            return error

        payload = params or {}
        exporter = _get_legacy_exporter()
        fmt_name = str(payload.get("format", "json"))

        try:
            fmt = legacy_mod.MemoryExportFormat(fmt_name)
        except ValueError:
            return {
                "status": "error",
                "code": "INVALID_EXPORT_FORMAT",
                "message": f"Unsupported export format: {fmt_name}",
            }

        try:
            category = payload.get("category")
            if category:
                record = exporter.export_by_category(
                    user_id=payload["user_id"],
                    category=category,
                    fmt=fmt,
                )
            else:
                record = exporter.export_all(user_id=payload["user_id"], fmt=fmt)
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "success",
            "data": _serialize_model(record),
            "policy": policy,
            "audit": _legacy_audit(
                artifact_type="MemoryExportRecord",
                operation="export",
                reversible=True,
            ),
        }

    async def _memory_legacy_transfer_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        transfer = _get_legacy_transfer()
        payload = params or {}
        action = str(payload.get("action", "create"))

        if action == "create":
            policy, error = _legacy_policy(payload, operation="transfer_create", allow_family=False)
            if error is not None:
                return error

            package = transfer.create_package(
                source_user_id=payload["source_user_id"],
                contents=payload.get("contents", {}),
                target_user_id=payload.get("target_user_id"),
            )
            valid, reason = transfer.validate_package(package)
            if not valid:
                return {
                    "status": "error",
                    "code": "CREDENTIAL_TRANSFER_FORBIDDEN",
                    "message": reason,
                }
            return {
                "status": "success",
                "data": _serialize_model(package),
                "policy": policy,
                "audit": _legacy_audit(
                    artifact_type="IdentityTransferPackage",
                    operation="transfer_create",
                    reversible=True,
                ),
            }

        if action == "apply":
            policy, error = _legacy_policy(payload, operation="transfer_apply", allow_family=True)
            if error is not None:
                return error

            package = transfer.get_package(payload["package_id"])
            if package is None:
                return {
                    "status": "error",
                    "code": "PACKAGE_NOT_FOUND",
                    "message": f"Unknown package_id: {payload['package_id']}",
                }
            applied = transfer.apply_package(package, payload["target_user_id"])
            if not applied:
                return {
                    "status": "error",
                    "code": "INVALID_TRANSFER_PACKAGE",
                    "message": "Transfer package could not be applied",
                }
            return {
                "status": "success",
                "data": _serialize_model(package),
                "policy": policy,
                "audit": _legacy_audit(
                    artifact_type="IdentityTransferPackage",
                    operation="transfer_apply",
                    reversible=True,
                ),
            }

        if action == "validate":
            package = transfer.get_package(payload["package_id"])
            if package is None:
                return {
                    "status": "error",
                    "code": "PACKAGE_NOT_FOUND",
                    "message": f"Unknown package_id: {payload['package_id']}",
                }
            valid, reason = transfer.validate_package(package)
            return {
                "status": "success",
                "data": {
                    "package_id": package.package_id,
                    "valid": valid,
                    "reason": reason,
                },
                "policy": {
                    "owner_domain": "D-Memory",
                    "credential_transfer_allowed": False,
                },
                "audit": _legacy_audit(
                    artifact_type="IdentityTransferPackage",
                    operation="transfer_validate",
                    reversible=True,
                ),
            }

        return {
            "status": "error",
            "code": "UNKNOWN_ACTION",
            "message": f"memory/transfer: unrecognized action {action}",
        }

    async def _memory_legacy_archive_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        payload = params or {}
        action = str(payload.get("action", "create"))
        persistence = _get_legacy_persistence()

        if action == "create":
            policy, error = _legacy_policy(payload, operation="archive", allow_family=False)
            if error is not None:
                return error

            archive = persistence.archive(
                memory_id=payload["memory_id"],
                replication_factor=int(payload.get("replication_factor", 3)),
            )
            return {
                "status": "success",
                "data": _serialize_model(archive),
                "policy": policy,
                "audit": _legacy_audit(
                    artifact_type="EternalArchive",
                    operation="archive",
                    reversible=True,
                ),
            }

        if action == "verify":
            ok = persistence.verify_integrity(payload["archive_id"])
            return {
                "status": "success",
                "data": {
                    "archive_id": payload["archive_id"],
                    "integrity_verified": ok,
                },
                "policy": {"owner_domain": "D-Memory"},
                "audit": _legacy_audit(
                    artifact_type="EternalArchive",
                    operation="archive_verify",
                    reversible=True,
                ),
            }

        if action == "stats":
            return {
                "status": "success",
                "data": persistence.get_archive_stats(),
                "policy": {"owner_domain": "D-Memory"},
                "audit": _legacy_audit(
                    artifact_type="EternalArchive",
                    operation="archive_stats",
                    reversible=True,
                ),
            }

        return {
            "status": "error",
            "code": "UNKNOWN_ACTION",
            "message": f"memory/archive: unrecognized action {action}",
        }

    async def _memory_legacy_restore_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> object:
        payload = params or {}
        policy, error = _legacy_policy(payload, operation="restore", allow_family=True)
        if error is not None:
            return error

        persistence = _get_legacy_persistence()
        archive_id = payload["archive_id"]
        if not persistence.verify_integrity(archive_id):
            return {
                "status": "error",
                "code": "INTEGRITY_FAILED",
                "message": f"Archive integrity verification failed for {archive_id}",
            }

        restored = persistence.restore(archive_id)
        if restored is None:
            return {
                "status": "error",
                "code": "ARCHIVE_NOT_FOUND",
                "message": f"Unknown archive_id: {archive_id}",
            }
        return {
            "status": "success",
            "data": restored,
            "policy": policy,
            "audit": _legacy_audit(
                artifact_type="EternalArchive",
                operation="restore",
                reversible=True,
            ),
        }

    router.register("memory", "gateway", _memory_gateway_handler)
    router.register("memory", "workspace", _memory_workspace_handler)
    router.register("memory", "fact", _fact_graph_handler)
    for resource in ("write", "query", "forget", "resolve"):
        router.register("memory", resource, _memory_unified_handler)
    router.register("memory", "export", _memory_legacy_export_handler)
    router.register("memory", "transfer", _memory_legacy_transfer_handler)
    router.register("memory", "archive", _memory_legacy_archive_handler)
    router.register("memory", "restore", _memory_legacy_restore_handler)

    _log.info("[*] D-Memory domain resources registered")
