from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Api Contract Validator ≡ Validator
# 内涵 ≝ {Api, Contract, Validator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ApiContractValidator)}
# 功能 ⊢ {Api_Contract, Contract_Validator, Validator_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
from dataclasses import dataclass

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)

TYPE_MAP: dict[str, type] = {
    "str": str,
    "int": int,
    "float": float,
    "bool": bool,
    "list": list,
    "dict": dict,
}


@dataclass
class ContractDefinition:
    name: str
    version: str
    request_schema: dict
    response_schema: dict
    deprecated: bool = False
    successor_version: str | None = None


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str]
    warnings: list[str]


@dataclass
class CompatResult:
    compatible: bool
    breaking_changes: list[str]
    additions: list[str]


class APIContractValidator(BaseMembrane):
    """Runtime API contract validation for BOS service boundaries."""

    def __init__(self) -> None:
        super().__init__(metadata_path=__file__)
        self._contracts: dict[tuple[str, str], ContractDefinition] = {}

    def register_contract(self, contract: ContractDefinition) -> None:
        key = (contract.name, contract.version)
        self._contracts[key] = contract
        logger.info("Registered contract %s v%s", contract.name, contract.version)

    def get_contract(self, name: str, version: str) -> ContractDefinition | None:
        return self._contracts.get((name, version))

    def list_contracts(self) -> list[ContractDefinition]:
        return sorted(self._contracts.values(), key=lambda c: (c.name, c.version))

    def validate_request(
        self, contract_name: str, version: str, payload: dict
    ) -> ValidationResult:
        return self._validate_payload(contract_name, version, payload, "request")

    def validate_response(
        self, contract_name: str, version: str, payload: dict
    ) -> ValidationResult:
        return self._validate_payload(contract_name, version, payload, "response")

    def _validate_payload(
        self,
        contract_name: str,
        version: str,
        payload: dict,
        direction: str,
    ) -> ValidationResult:
        contract = self.get_contract(contract_name, version)
        if contract is None:
            return ValidationResult(
                valid=False,
                errors=[f"Contract '{contract_name}' v{version} not found"],
                warnings=[],
            )

        schema = (
            contract.request_schema
            if direction == "request"
            else contract.response_schema
        )
        errors: list[str] = []
        warnings: list[str] = []

        if contract.deprecated:
            msg = f"Contract '{contract_name}' v{version} is deprecated"
            if contract.successor_version:
                msg += f"; migrate to v{contract.successor_version}"
            warnings.append(msg)

        for key, expected_type_name in schema.items():
            if key not in payload:
                errors.append(f"Missing required field: '{key}'")
                continue
            expected_type = TYPE_MAP.get(expected_type_name)
            if expected_type and not isinstance(payload[key], expected_type):
                errors.append(
                    f"Field '{key}': expected {expected_type_name}, "
                    f"got {type(payload[key]).__name__}"
                )

        return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)

    def check_backward_compat(
        self, contract_name: str, old_version: str, new_version: str
    ) -> CompatResult:
        old = self.get_contract(contract_name, old_version)
        new = self.get_contract(contract_name, new_version)
        if old is None or new is None:
            missing = old_version if old is None else new_version
            return CompatResult(
                compatible=False,
                breaking_changes=[
                    f"Contract '{contract_name}' v{missing} not found"
                ],
                additions=[],
            )

        breaking_changes: list[str] = []
        additions: list[str] = []

        for schema_label, old_schema, new_schema in [
            ("request_schema", old.request_schema, new.request_schema),
            ("response_schema", old.response_schema, new.response_schema),
        ]:
            for key in old_schema:
                if key not in new_schema:
                    breaking_changes.append(
                        f"Removed '{key}' from {schema_label}"
                    )
            for key in new_schema:
                if key not in old_schema:
                    additions.append(f"Added '{key}' to {schema_label}")

        return CompatResult(
            compatible=len(breaking_changes) == 0,
            breaking_changes=breaking_changes,
            additions=additions,
        )
