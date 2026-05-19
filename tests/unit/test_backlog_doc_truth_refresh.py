from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_product_architecture_and_getting_started_pages_align_runtime_truth() -> None:
    product_architecture = _read("PRODUCT_ARCHITECTURE.md")
    installation = _read("docs/01-users/01-getting-started/01-installation.md")
    quick_start = _read("docs/01-users/01-getting-started/02-quick-start.md")
    first_task = _read("docs/01-users/01-getting-started/03-first-task.md")

    assert "runtime core default path" in product_architecture
    assert "query_sync(" in product_architecture
    assert "task → approval" in product_architecture

    assert "requirements/core.txt" in installation
    assert "bin/bos init" in installation
    assert "bin/bos doctor" in installation

    assert "lower-maturity surfaces" in quick_start
    assert "bin/bos approval pending --limit 10" in quick_start

    assert "bos approval guide" in first_task
    assert "bos approval doctor" in first_task


def test_memory_and_bos_uri_reference_pages_capture_frozen_wave1_contract() -> None:
    memory_api = _read("docs/02-developers/03-api/67-memory-api-reference.md")
    bos_uri_reference = _read("docs/60-api/bos-uri-v1-reference.md")
    contract_matrix = _read("docs/60-api/68-bos-execution-contract-matrix.md")

    assert "get_default_unified_memory_api()" in memory_api
    assert "build_default_unified_memory_api()" in memory_api
    assert "query_sync(" in memory_api
    assert "best-effort basis" in memory_api

    assert "session_auto_attach_and_gate" in bos_uri_reference
    assert "passthrough_only" in bos_uri_reference
    assert "bos://execution/swarm/governance_action" in bos_uri_reference

    assert "session_auto_attach_and_gate" in contract_matrix
    assert "passthrough_only" in contract_matrix
    assert "bos task submit --intent" in contract_matrix
    assert "bos approval pending --limit 10" in contract_matrix
