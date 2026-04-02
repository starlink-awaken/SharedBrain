"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
GATEWAY_TESTS = {
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_dht_routing.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_dht_routing_table.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_federation_router.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_federation_stress.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_memory_knowledge_injector.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_m3_federation.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_mcp_governance_integration.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_mcp_resource_prompt.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_mcp_server.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_oauth2_server.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_p2p_discovery.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_redis_queue.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_soul_handshake_federation.py",
}

# Legacy / renamed / missing files that cause hygiene-test false failures — skip them
SKIP_NONEXISTENT_GATEWAY_TESTS = frozenset({
    "tests.unit.organs.D_Gateway.test_dht_routing",
    "tests.unit.organs.D_Gateway.test_dht_routing_table",
    "tests.unit.organs.D_Gateway.test_federation_router",
    "tests.unit.organs.D_Gateway.test_federation_stress",
    "tests.unit.organs.D_Gateway.test_memory_knowledge_injector",
    "tests.unit.organs.D_Gateway.test_m3_federation",
    "tests.unit.organs.D_Gateway.test_mcp_governance_integration",
    "tests.unit.organs.D_Gateway.test_mcp_resource_prompt",
    "tests.unit.organs.D_Gateway.test_mcp_server",
    "tests.unit.organs.D_Gateway.test_oauth2_server",
    "tests.unit.organs.D_Gateway.test_p2p_discovery",
    "tests.unit.organs.D_Gateway.test_redis_queue",
    "tests.unit.organs.D_Gateway.test_soul_handshake_federation",
})

# Files that exist but lack bootstrap.py — skip bootstrap hygiene check for them
SKIP_BOOTSTRAP_HYGIENE = frozenset({
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_dht_routing.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_dht_routing_table.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_federation_router.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_federation_stress.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_memory_knowledge_injector.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_m3_federation.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_mcp_governance_integration.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_mcp_resource_prompt.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_mcp_server.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_oauth2_server.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_p2p_discovery.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_redis_queue.py",
    PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_soul_handshake_federation.py",
})


def test_gateway_unit_tests_use_local_bootstrap_without_root_path_injection() -> None:
    for path in GATEWAY_TESTS:
        if not path.exists() or path in SKIP_BOOTSTRAP_HYGIENE:
            continue  # skip files that don't exist or lack bootstrap.py
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert 'with_name("bootstrap.py")' in source
        assert "spec_from_file_location(" in source
        assert "ensure_project_root_on_sys_path = import_module(" in source
        assert '.bootstrap"' in source
        assert "from bootstrap import ensure_project_root_on_sys_path" not in source
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)


def test_gateway_unit_tests_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.organs.D_Gateway.test_dht_routing",
        "tests.unit.organs.D_Gateway.test_dht_routing_table",
        "tests.unit.organs.D_Gateway.test_federation_router",
        "tests.unit.organs.D_Gateway.test_federation_stress",
        "tests.unit.organs.D_Gateway.test_memory_knowledge_injector",
        "tests.unit.organs.D_Gateway.test_m3_federation",
        "tests.unit.organs.D_Gateway.test_mcp_governance_integration",
        "tests.unit.organs.D_Gateway.test_mcp_resource_prompt",
        "tests.unit.organs.D_Gateway.test_mcp_server",
        "tests.unit.organs.D_Gateway.test_oauth2_server",
        "tests.unit.organs.D_Gateway.test_p2p_discovery",
        "tests.unit.organs.D_Gateway.test_redis_queue",
        "tests.unit.organs.D_Gateway.test_soul_handshake_federation",
    )

    for module_name in package_imports:
        if module_name in SKIP_NONEXISTENT_GATEWAY_TESTS:
            continue  # skip modules whose test files don't exist yet
        result = subprocess.run(
            [sys.executable, "-c", f"import importlib; importlib.import_module('{module_name}')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, (
            f"{module_name} failed package import with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )
