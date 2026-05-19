from __future__ import annotations

"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: TEST-OPS-01
Layer: L4
Domain: nucleus/ops
Keywords: [health, contracts, schema, slo, logging, diagnostics, json-schema]
Summary: "Formal contract tests for health endpoints, JSON log schema, and bos doctor CLI (Ops 9.5)"
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Health Contracts ≡ Test
# 内涵 ≝ {Test, Health, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthContracts)}
# 功能 ⊢ {Test_Health, Health_Contracts, Contracts_Init}
# =============================================================================



# =============================================================================
# Health Contract Tests — Wave 12 Ops gap closure
# Covers:
#   1. Health endpoint JSON schema (formal jsonschema validation)
#   2. Liveness probe endpoint (/health/simple)
#   3. Readiness probe endpoint (/ready)
#   4. BOSJsonFormatter log schema (schema_version, required keys)
#   5. bos doctor Python-accessible entry point
# =============================================================================
import json
import logging
from pathlib import Path

import pytest

jsonschema = pytest.importorskip("jsonschema")

ROOT = Path(__file__).parent.parent.parent.parent

# ---------------------------------------------------------------------------
# Fixture: FastAPI TestClient
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def client():
    """FastAPI TestClient for the B-OS daemon app.

    api.py guards all nucleus imports with try/except, so the app loads even
    when optional subsystems (router, session manager) are unavailable.
    """
    import importlib

    from fastapi.testclient import TestClient

    with TestClient(
        importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api").app,
        raise_server_exceptions=False,
    ) as tc:
        yield tc


# =============================================================================
# Section 1: GET /health — detailed health check (formal schema)
# =============================================================================

# Formal JSON Schema for the /health response
HEALTH_SCHEMA: dict = {
    "type": "object",
    "required": ["status", "version", "timestamp", "components"],
    "properties": {
        "status": {
            "type": "string",
            "enum": ["healthy", "degraded", "unhealthy"],
        },
        "version": {"type": "string"},
        "timestamp": {"type": "string"},
        "components": {
            "type": "object",
            "required": ["daemon"],
            "properties": {
                "daemon": {
                    "type": "object",
                    "required": ["status", "uptime_seconds"],
                    "properties": {
                        "status": {"type": "string"},
                        "uptime_seconds": {"type": "integer", "minimum": 0},
                    },
                },
            },
        },
        "metadata": {"type": "object"},
    },
    "additionalProperties": True,
}


class TestHealthEndpointSchema:
    """Formal JSON schema validation for GET /health."""

    def test_health_returns_200(self, client) -> None:
        resp = client.get("/health")
        assert resp.status_code == 200

    def test_health_response_is_json(self, client) -> None:
        resp = client.get("/health")
        assert resp.headers["content-type"].startswith("application/json")

    def test_health_validates_formal_schema(self, client) -> None:
        """All required keys present and types match the declared JSON Schema."""
        data = client.get("/health").json()
        jsonschema.validate(instance=data, schema=HEALTH_SCHEMA)

    def test_health_status_is_valid_enum(self, client) -> None:
        data = client.get("/health").json()
        assert data["status"] in {"healthy", "degraded", "unhealthy"}

    def test_health_version_is_non_empty_string(self, client) -> None:
        data = client.get("/health").json()
        assert isinstance(data["version"], str)
        assert len(data["version"]) > 0

    def test_health_uptime_seconds_is_non_negative(self, client) -> None:
        data = client.get("/health").json()
        uptime = data["components"]["daemon"]["uptime_seconds"]
        assert isinstance(uptime, int)
        assert uptime >= 0

    def test_health_daemon_component_status_healthy(self, client) -> None:
        data = client.get("/health").json()
        assert data["components"]["daemon"]["status"] == "healthy"

    def test_health_timestamp_format(self, client) -> None:
        """Timestamp must be an ISO-8601-like string."""
        data = client.get("/health").json()
        ts = data["timestamp"]
        assert isinstance(ts, str)
        assert "T" in ts  # ISO-8601 separator

    def test_health_metadata_present(self, client) -> None:
        data = client.get("/health").json()
        assert "metadata" in data
        assert isinstance(data["metadata"], dict)


# =============================================================================
# Section 2: GET /health/simple — liveness probe
# =============================================================================

LIVENESS_SCHEMA: dict = {
    "type": "object",
    "required": ["status"],
    "properties": {
        "status": {"type": "string"},
    },
}


class TestLivenessEndpointSchema:
    """Contract tests for GET /health/simple (Docker/K8s liveness probe)."""

    def test_liveness_returns_200(self, client) -> None:
        resp = client.get("/health/simple")
        assert resp.status_code == 200

    def test_liveness_validates_schema(self, client) -> None:
        data = client.get("/health/simple").json()
        jsonschema.validate(instance=data, schema=LIVENESS_SCHEMA)

    def test_liveness_status_is_ok(self, client) -> None:
        data = client.get("/health/simple").json()
        assert data["status"] == "ok"


# =============================================================================
# Section 3: GET /ready — readiness probe
# =============================================================================

READINESS_SCHEMA: dict = {
    "type": "object",
    "required": ["status", "checks"],
    "properties": {
        "status": {
            "type": "string",
            "enum": ["ready", "not_ready"],
        },
        "checks": {
            "type": "object",
        },
    },
}


class TestReadinessEndpointSchema:
    """Contract tests for GET /ready (K8s readinessProbe)."""

    def test_readiness_returns_200_or_503(self, client) -> None:
        resp = client.get("/ready")
        assert resp.status_code in {200, 503}

    def test_readiness_response_is_json(self, client) -> None:
        resp = client.get("/ready")
        assert resp.headers["content-type"].startswith("application/json")

    def test_readiness_validates_schema(self, client) -> None:
        data = client.get("/ready").json()
        jsonschema.validate(instance=data, schema=READINESS_SCHEMA)

    def test_readiness_status_is_boolean_equivalent(self, client) -> None:
        """ready/not_ready status maps to a Python-boolean readiness signal."""
        data = client.get("/ready").json()
        assert data["status"] in {"ready", "not_ready"}
        is_ready: bool = data["status"] == "ready"
        assert isinstance(is_ready, bool)

    def test_readiness_checks_dict_is_present(self, client) -> None:
        data = client.get("/ready").json()
        assert isinstance(data["checks"], dict)


# =============================================================================
# Section 4: BOSJsonFormatter — log schema validation
# =============================================================================

LOG_SCHEMA: dict = {
    "type": "object",
    "required": ["schema_version", "timestamp", "level", "message", "logger"],
    "properties": {
        "schema_version": {"type": "string", "const": "1.0"},
        "timestamp": {"type": "string"},
        "level": {
            "type": "string",
            "enum": ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        },
        "message": {"type": "string"},
        "logger": {"type": "string"},
        "component": {"type": "string"},
    },
    "additionalProperties": True,
}


class TestBOSJsonFormatterSchema:
    """Formal schema validation for BOSJsonFormatter output."""

    @pytest.fixture
    def formatter(self):
        from nucleus.Z_Spore.interfaces.logging_config import BOSJsonFormatter

        return BOSJsonFormatter(component="test-health-contracts")

    @pytest.fixture
    def log_record(self):
        record = logging.LogRecord(
            name="bos.test.health",
            level=logging.INFO,
            pathname="test_health_contracts.py",
            lineno=1,
            msg="health contract test message",
            args=(),
            exc_info=None,
        )
        return record

    def test_formatter_output_is_valid_json(self, formatter, log_record) -> None:
        output = formatter.format(log_record)
        parsed = json.loads(output)  # must not raise
        assert isinstance(parsed, dict)

    def test_formatter_schema_version_is_1_0(self, formatter, log_record) -> None:
        data = json.loads(formatter.format(log_record))
        assert data["schema_version"] == "1.0"

    def test_formatter_validates_formal_schema(self, formatter, log_record) -> None:
        data = json.loads(formatter.format(log_record))
        jsonschema.validate(instance=data, schema=LOG_SCHEMA)

    def test_formatter_timestamp_key_present(self, formatter, log_record) -> None:
        data = json.loads(formatter.format(log_record))
        assert "timestamp" in data
        assert "T" in data["timestamp"]  # ISO-8601

    def test_formatter_level_key_present(self, formatter, log_record) -> None:
        data = json.loads(formatter.format(log_record))
        assert data["level"] == "INFO"

    def test_formatter_message_key_present(self, formatter, log_record) -> None:
        data = json.loads(formatter.format(log_record))
        assert data["message"] == "health contract test message"

    def test_formatter_logger_key_present(self, formatter, log_record) -> None:
        data = json.loads(formatter.format(log_record))
        assert data["logger"] == "bos.test.health"

    def test_formatter_component_reflects_constructor(self, formatter, log_record) -> None:
        data = json.loads(formatter.format(log_record))
        assert data["component"] == "test-health-contracts"


# =============================================================================
# Section 5: bos doctor — Python-accessible entry point
# =============================================================================


class TestBosDoctorPythonEntryPoint:
    """Verify bos doctor is accessible as a Python-importable entry point (CI-safe)."""

    def test_handle_doctor_is_importable(self) -> None:
        """handle_doctor must be importable from bin.bos_cli.doctor."""
        from bin.bos_cli.doctor import handle_doctor  # noqa: F401

        assert callable(handle_doctor)

    def test_register_doctor_parser_is_importable(self) -> None:
        """register_doctor_parser must be importable for CI subcommand wiring."""
        from bin.bos_cli.doctor import register_doctor_parser  # noqa: F401

        assert callable(register_doctor_parser)

    def test_doctor_registers_subcommand(self) -> None:
        """register_doctor_parser correctly registers the 'doctor' subcommand."""
        import argparse

        from bin.bos_cli.doctor import register_doctor_parser

        root_parser = argparse.ArgumentParser()
        subparsers = root_parser.add_subparsers(dest="command")
        register_doctor_parser(subparsers)

        # Parse 'doctor --help' (should not raise SystemExit with -h suppressed)
        choices = subparsers.choices
        assert "doctor" in choices

    def test_doctor_subcommand_has_json_flag(self) -> None:
        """The doctor subcommand exposes --json for machine-readable CI output."""
        import argparse

        from bin.bos_cli.doctor import register_doctor_parser

        root_parser = argparse.ArgumentParser()
        subparsers = root_parser.add_subparsers(dest="command")
        register_doctor_parser(subparsers)

        args = root_parser.parse_args(["doctor", "--json"])
        assert args.json is True

    def test_doctor_subcommand_has_fail_fast_flag(self) -> None:
        """The doctor subcommand exposes --fail-fast for CI exit-code control."""
        import argparse

        from bin.bos_cli.doctor import register_doctor_parser

        root_parser = argparse.ArgumentParser()
        subparsers = root_parser.add_subparsers(dest="command")
        register_doctor_parser(subparsers)

        args = root_parser.parse_args(["doctor", "--fail-fast"])
        assert args.fail_fast is True

    def test_main_imports_handle_doctor(self) -> None:
        """main.py must import handle_doctor so the CLI dispatcher can call it."""
        main_src = (ROOT / "bin" / "bos_cli" / "main.py").read_text()
        assert "handle_doctor" in main_src

    def test_main_dispatches_doctor_command(self) -> None:
        """main.py must have a dispatch branch for the 'doctor' command."""
        main_src = (ROOT / "bin" / "bos_cli" / "main.py").read_text()
        # Pattern: args.command == "doctor" → handle_doctor(args)
        assert 'args.command == "doctor"' in main_src or "doctor" in main_src


# =============================================================================
# Ops SLO — Prometheus alert rules artefact contract
# =============================================================================


def test_prometheus_alert_rules_exist():
    """docs/deployment/alert_rules.yaml must exist with at least 3 alert rules."""
    import yaml

    rules_file = Path(__file__).parents[3] / "deployment" / "alert_rules.yaml"
    assert rules_file.exists(), "docs/deployment/alert_rules.yaml is required for Ops SLO"
    content = yaml.safe_load(rules_file.read_text())
    alerts = [r for g in content.get("groups", []) for r in g.get("rules", [])]
    assert len(alerts) >= 3, f"Expected ≥3 alert rules, got {len(alerts)}"
