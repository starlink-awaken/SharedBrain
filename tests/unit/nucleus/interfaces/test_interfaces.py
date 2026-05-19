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
# Test Interfaces ≡ Test
# 内涵 ≝ {Test, Interfaces}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInterfaces)}
# 功能 ⊢ {Test_Interfaces, Init_Test, Validate_Interfaces}
# =============================================================================

"""
---
Type: tests
Status: active
Layer: nucleus/interfaces
Summary: Interface contract tests covering IOrgan, ISynapseWorker, custom exceptions, BOS URI, and Role
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
---

10 interface contract tests for nucleus/interfaces — verifies ABC method requirements,
custom exception message formats, BOS URI validation, and Role attribute structure.
"""

import inspect

import pytest

from nucleus.Z_Spore.interfaces.exceptions import (
    ContractViolationError,
    PermissionDeniedError,
)
from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt

# ---------------------------------------------------------------------------
# Helpers — minimal concrete implementation of ISynapseWorker
# ---------------------------------------------------------------------------


class _ConcreteWorker(ISynapseWorker):
    """Minimal fully-compliant ISynapseWorker used across contract tests."""

    def describe(self) -> AgentCard:
        return AgentCard(capabilities=["test"], cost_class="low", mode="active")

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        return Receipt(envelope_id=envelope.id, status="ACCEPTED", estimated_eu=0.5)

    def heartbeat(self) -> dict:
        return {"status": "healthy", "current_load": 0.0, "active_tasks": 0}


# ---------------------------------------------------------------------------
# Fix 1: IOrgan-equivalent contract — ISynapseWorker serves as the canonical
# "organ interface" in B-OS (maps to IOrgan describe/accept/heartbeat pattern)
# ---------------------------------------------------------------------------


class TestIOrganContractRequiresDescribe:
    """test_iorgan_contract_requires_describe — ISynapseWorker must declare describe()."""

    def test_iorgan_contract_requires_describe(self):
        """ISynapseWorker defines an abstract describe() method."""
        assert hasattr(ISynapseWorker, "describe")
        method = ISynapseWorker.describe
        assert callable(method)
        # abstractmethod flag is set
        assert getattr(method, "__isabstractmethod__", False), (
            "describe() must be declared @abstractmethod on ISynapseWorker"
        )


class TestIOrganContractRequiresAccept:
    """test_iorgan_contract_requires_accept — ISynapseWorker must declare accept()."""

    def test_iorgan_contract_requires_accept(self):
        """ISynapseWorker defines an abstract accept() method."""
        assert hasattr(ISynapseWorker, "accept")
        method = ISynapseWorker.accept
        assert callable(method)
        assert getattr(method, "__isabstractmethod__", False), (
            "accept() must be declared @abstractmethod on ISynapseWorker"
        )


class TestIOrganContractRequiresHeartbeat:
    """test_iorgan_contract_requires_heartbeat — ISynapseWorker must declare heartbeat()."""

    def test_iorgan_contract_requires_heartbeat(self):
        """ISynapseWorker defines an abstract heartbeat() method."""
        assert hasattr(ISynapseWorker, "heartbeat")
        method = ISynapseWorker.heartbeat
        assert callable(method)
        assert getattr(method, "__isabstractmethod__", False), (
            "heartbeat() must be declared @abstractmethod on ISynapseWorker"
        )


# ---------------------------------------------------------------------------
# Fix 2: Concrete ISynapseWorker implementation — all methods
# ---------------------------------------------------------------------------


class TestIWorkerImplementsAllMethods:
    """test_iworker_implements_all_methods — concrete subclass satisfies full ABC."""

    def test_iworker_implements_all_methods(self):
        """A class implementing describe/accept/heartbeat can be instantiated."""
        worker = _ConcreteWorker()
        assert isinstance(worker, ISynapseWorker)

        card = worker.describe()
        assert isinstance(card, AgentCard)
        assert card.capabilities == ["test"]

        env = MessageEnvelope(source="src", target="tgt", type="COMMAND")
        receipt = worker.accept(env)
        assert isinstance(receipt, Receipt)
        assert receipt.status == "ACCEPTED"

        hb = worker.heartbeat()
        assert hb["status"] == "healthy"
        assert "current_load" in hb
        assert "active_tasks" in hb


# ---------------------------------------------------------------------------
# Fix 3: IMemory interface existence check
# ---------------------------------------------------------------------------


class TestIMemoryInterfaceExists:
    """test_imemory_interface_exists — IMemory or IBlobProvider interface is present."""

    def test_imemory_interface_exists(self):
        """nucleus.interfaces.storage exposes storage provider interfaces."""
        from nucleus.Z_Spore.interfaces import storage as storage_mod

        # IBlobProvider acts as the memory-like blob storage contract
        assert hasattr(storage_mod, "IBlobProvider"), (
            "nucleus.interfaces.storage must define IBlobProvider"
        )
        iface = storage_mod.IBlobProvider
        assert inspect.isabstract(iface), "IBlobProvider must be an abstract class"
        # Must declare core lifecycle methods
        for method_name in ("connect", "disconnect", "is_healthy"):
            assert hasattr(iface, method_name), (
                f"IBlobProvider must define abstract method: {method_name}"
            )


# ---------------------------------------------------------------------------
# Fix 4: ISecurity interface existence check
# ---------------------------------------------------------------------------


class TestISecurityInterfaceExists:
    """test_isecurity_interface_exists — Role interface provides security primitives."""

    def test_isecurity_interface_exists(self):
        """nucleus.interfaces.role provides Role / Permission security interfaces."""
        from nucleus.Z_Spore.interfaces import role as role_mod

        assert hasattr(role_mod, "Role"), "nucleus.interfaces.role must define Role"
        assert hasattr(role_mod, "Permission"), "nucleus.interfaces.role must define Permission"
        assert hasattr(role_mod, "ActionType"), (
            "nucleus.interfaces.role must define ActionType enum"
        )
        # Verify ActionType has canonical permission verbs
        from nucleus.Z_Spore.interfaces.role import ActionType

        assert ActionType.READ == "read"
        assert ActionType.WRITE == "write"


# ---------------------------------------------------------------------------
# Fix 5: ContractViolationError message format
# ---------------------------------------------------------------------------


class TestContractViolationErrorMessage:
    """test_contract_violation_error_message — error message lists cls_name + missing methods."""

    def test_contract_violation_error_message(self):
        """ContractViolationError embeds class name and missing method list in str."""
        err = ContractViolationError("MyOrgan", ["describe", "heartbeat"])
        msg = str(err)
        assert "MyOrgan" in msg, "Error message must include the class name"
        assert "describe" in msg, "Error message must include missing method names"
        assert "heartbeat" in msg

    def test_contract_violation_error_attributes(self):
        """ContractViolationError preserves cls_name and missing_methods attributes."""
        err = ContractViolationError("BadOrgan", ["accept"])
        assert err.cls_name == "BadOrgan"
        assert "accept" in err.missing_methods

    def test_contract_violation_error_is_type_error(self):
        """ContractViolationError is a subclass of TypeError."""
        err = ContractViolationError("X", [])
        assert isinstance(err, TypeError)


# ---------------------------------------------------------------------------
# Fix 6: PermissionDeniedError message format
# ---------------------------------------------------------------------------


class TestPermissionDeniedErrorMessage:
    """test_permission_denied_error_message — error message contains agent_id and operation."""

    def test_permission_denied_error_message(self):
        """PermissionDeniedError embeds agent_id and operation in the error string."""
        err = PermissionDeniedError("agent-007", "write_blob")
        msg = str(err)
        assert "agent-007" in msg, "Error message must include the agent_id"
        assert "write_blob" in msg, "Error message must include the operation"

    def test_permission_denied_error_is_permission_error(self):
        """PermissionDeniedError is a subclass of PermissionError."""
        err = PermissionDeniedError("a", "op")
        assert isinstance(err, PermissionError)

    def test_permission_denied_error_attributes(self):
        """PermissionDeniedError exposes agent_id and operation attributes."""
        err = PermissionDeniedError("nucleus", "delete_all")
        assert err.agent_id == "nucleus"
        assert err.operation == "delete_all"


# ---------------------------------------------------------------------------
# Fix 7: BOS URI format validation
# ---------------------------------------------------------------------------


class TestBosUriFormatValidation:
    """test_bos_uri_format_validation — BOSUri parses and validates bos:// scheme URIs."""

    def test_bos_uri_format_validation(self):
        """BOSUri parses a valid bos://domain/resource/action URI correctly."""
        from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

        uri = BOSUri.parse("bos://economy/token/transfer")
        assert uri.scheme == "bos"
        assert uri.domain == "economy"
        assert uri.resource == "token"
        assert uri.action == "transfer"

    def test_bos_uri_str_round_trip(self):
        """BOSUri.__str__ produces a canonical bos:// URI string."""
        from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

        uri = BOSUri.parse("bos://execution/task/run")
        uri_str = str(uri)
        assert uri_str.startswith("bos://"), f"Expected bos:// prefix, got: {uri_str}"
        assert "execution" in uri_str

    def test_bos_uri_invalid_scheme_raises(self):
        """BOSUri rejects URIs with a non-bos scheme."""
        from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

        with pytest.raises((ValueError, TypeError)):
            BOSUri.parse("http://economy/token/transfer")


# ---------------------------------------------------------------------------
# Fix 8: Role interface attributes
# ---------------------------------------------------------------------------


class TestRoleInterfaceAttributes:
    """test_role_interface_attributes — Role exposes soul, identity, and permission helpers."""

    def test_role_interface_attributes(self):
        """Role constructed from a minimal soul dict exposes expected attributes."""
        from nucleus.Z_Spore.interfaces.role import Role

        soul = {
            "identity": {"role_id": "test-role"},
            "characteristics": {
                "constraints": [{"name": "can_read", "resource": "storage/*", "actions": ["read"]}]
            },
        }
        role = Role(soul)
        # soul attribute
        assert hasattr(role, "soul"), "Role must expose a 'soul' attribute"
        # get_permissions returns list
        perms = role.get_permissions()
        assert isinstance(perms, list)
        assert len(perms) == 1
        assert perms[0].name == "can_read"

    def test_role_invalidate_permissions_cache(self):
        """Role.invalidate_permissions_cache() resets cached permissions."""
        from nucleus.Z_Spore.interfaces.role import Role

        role = Role({"identity": {"role_id": "r1"}, "characteristics": {"constraints": []}})
        role.get_permissions()  # populate cache
        role.invalidate_permissions_cache()
        assert role._perm_cache is None
