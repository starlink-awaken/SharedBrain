from __future__ import annotations

"""
---
Type: test
Status: ACTIVE
Layer: L0
Summary: 'Unit tests for API Contract Validator'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Api Contract Validator ≡ Test
# 内涵 ≝ {Test, Api, Contract, Validator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestApiContractValidator)}
# 功能 ⊢ {Test_Api, Api_Contract, Contract_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.organs.api_contract_validator import (
    APIContractValidator,
    ContractDefinition,
)


@pytest.fixture()
def validator():
    return APIContractValidator()


@pytest.fixture()
def sample_contract():
    return ContractDefinition(
        name="user.create",
        version="1.0",
        request_schema={"username": "str", "age": "int"},
        response_schema={"id": "str", "created": "bool"},
    )


@pytest.fixture()
def deprecated_contract():
    return ContractDefinition(
        name="user.create",
        version="0.9",
        request_schema={"username": "str"},
        response_schema={"id": "str"},
        deprecated=True,
        successor_version="1.0",
    )


class TestContractRegistry:
    def test_register_and_list_contracts(self, validator: APIContractValidator):
        c1 = ContractDefinition(
            name="beta",
            version="1.0",
            request_schema={},
            response_schema={},
        )
        c2 = ContractDefinition(
            name="alpha",
            version="2.0",
            request_schema={},
            response_schema={},
        )
        validator.register_contract(c1)
        validator.register_contract(c2)

        result = validator.list_contracts()
        assert len(result) == 2
        assert result[0].name == "alpha"
        assert result[1].name == "beta"

    def test_get_contract_found(
        self, validator: APIContractValidator, sample_contract: ContractDefinition
    ):
        validator.register_contract(sample_contract)
        found = validator.get_contract("user.create", "1.0")
        assert found is not None
        assert found.name == "user.create"
        assert found.version == "1.0"

    def test_get_contract_not_found(self, validator: APIContractValidator):
        assert validator.get_contract("nonexistent", "1.0") is None


class TestRequestValidation:
    def test_validate_request_success(
        self, validator: APIContractValidator, sample_contract: ContractDefinition
    ):
        validator.register_contract(sample_contract)
        result = validator.validate_request(
            "user.create", "1.0", {"username": "alice", "age": 30}
        )
        assert result.valid is True
        assert result.errors == []

    def test_validate_request_missing_key(
        self, validator: APIContractValidator, sample_contract: ContractDefinition
    ):
        validator.register_contract(sample_contract)
        result = validator.validate_request(
            "user.create", "1.0", {"username": "alice"}
        )
        assert result.valid is False
        assert any("age" in e for e in result.errors)

    def test_validate_request_wrong_type(
        self, validator: APIContractValidator, sample_contract: ContractDefinition
    ):
        validator.register_contract(sample_contract)
        result = validator.validate_request(
            "user.create", "1.0", {"username": "alice", "age": "not_an_int"}
        )
        assert result.valid is False
        assert any("expected int" in e for e in result.errors)

    def test_validate_request_deprecated_warning(
        self,
        validator: APIContractValidator,
        deprecated_contract: ContractDefinition,
    ):
        validator.register_contract(deprecated_contract)
        result = validator.validate_request(
            "user.create", "0.9", {"username": "alice"}
        )
        assert result.valid is True
        assert len(result.warnings) == 1
        assert "deprecated" in result.warnings[0]
        assert "v1.0" in result.warnings[0]

    def test_validate_request_contract_not_found(
        self, validator: APIContractValidator
    ):
        result = validator.validate_request(
            "unknown", "1.0", {"key": "value"}
        )
        assert result.valid is False
        assert any("not found" in e for e in result.errors)


class TestResponseValidation:
    def test_validate_response_success(
        self, validator: APIContractValidator, sample_contract: ContractDefinition
    ):
        validator.register_contract(sample_contract)
        result = validator.validate_response(
            "user.create", "1.0", {"id": "abc-123", "created": True}
        )
        assert result.valid is True
        assert result.errors == []


class TestBackwardCompatibility:
    def test_check_backward_compat_compatible(
        self, validator: APIContractValidator
    ):
        v1 = ContractDefinition(
            name="svc",
            version="1.0",
            request_schema={"a": "str"},
            response_schema={"b": "int"},
        )
        v2 = ContractDefinition(
            name="svc",
            version="2.0",
            request_schema={"a": "str"},
            response_schema={"b": "int"},
        )
        validator.register_contract(v1)
        validator.register_contract(v2)

        result = validator.check_backward_compat("svc", "1.0", "2.0")
        assert result.compatible is True
        assert result.breaking_changes == []

    def test_check_backward_compat_breaking(
        self, validator: APIContractValidator
    ):
        v1 = ContractDefinition(
            name="svc",
            version="1.0",
            request_schema={"a": "str", "b": "int"},
            response_schema={"x": "str"},
        )
        v2 = ContractDefinition(
            name="svc",
            version="2.0",
            request_schema={"a": "str"},
            response_schema={"x": "str"},
        )
        validator.register_contract(v1)
        validator.register_contract(v2)

        result = validator.check_backward_compat("svc", "1.0", "2.0")
        assert result.compatible is False
        assert any("b" in bc for bc in result.breaking_changes)

    def test_check_backward_compat_additions(
        self, validator: APIContractValidator
    ):
        v1 = ContractDefinition(
            name="svc",
            version="1.0",
            request_schema={"a": "str"},
            response_schema={"x": "str"},
        )
        v2 = ContractDefinition(
            name="svc",
            version="2.0",
            request_schema={"a": "str", "c": "bool"},
            response_schema={"x": "str", "y": "dict"},
        )
        validator.register_contract(v1)
        validator.register_contract(v2)

        result = validator.check_backward_compat("svc", "1.0", "2.0")
        assert result.compatible is True
        assert any("c" in a for a in result.additions)
        assert any("y" in a for a in result.additions)
        assert len(result.additions) == 2
