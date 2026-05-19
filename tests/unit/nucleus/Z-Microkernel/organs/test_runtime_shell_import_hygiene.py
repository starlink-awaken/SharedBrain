from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for runtime shell tests around bus, logging, retrieval, and distributed components.
Tags:
  - tests
  - nucleus
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Runtime Shell Import Hygiene ≡ Test
# 内涵 ≝ {Test, Runtime, Shell, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRuntimeShellImportHygiene)}
# 功能 ⊢ {Test_Runtime, Runtime_Shell, Shell_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def _source(name: str) -> str:
    return (PROJECT_ROOT / f"tests/unit/nucleus/Z-Microkernel/organs/{name}").read_text(
        encoding="utf-8"
    )


def test_runtime_shell_tests_use_canonical_imports() -> None:
    cognitive_bus_source = _source("test_cognitive_bus.py")
    hybrid_source = _source("test_hybrid_retrieval.py")
    logging_source = _source("test_logging_context.py")
    distributed_source = _source("test_distributed_components.py")

    for source in (
        cognitive_bus_source,
        hybrid_source,
        logging_source,
        distributed_source,
    ):
        assert "sys.path.insert" not in source

    assert re.search(r"^\s*from cognitive_bus import", cognitive_bus_source, re.MULTILINE) is None
    assert "organs.D_Execution.organs.engine.cognitive_bus" in cognitive_bus_source

    assert re.search(r"^\s*from cognitive_gateway import", hybrid_source, re.MULTILINE) is None
    assert (
        "from organs.D_Execution.organs.engine.cognitive_gateway import CognitiveGateway"
        in hybrid_source
    )

    assert re.search(r"^\s*from logging_context import", logging_source, re.MULTILINE) is None
    assert "from nucleus.Z_Microkernel.organs.logging_context import (" in logging_source

    assert (
        re.search(r"^\s*from distributed_message_janitor import", distributed_source, re.MULTILINE)
        is None
    )
    assert (
        re.search(r"^\s*from persistent_rate_limiter import", distributed_source, re.MULTILINE)
        is None
    )
    assert re.search(r"^\s*from synapse import", distributed_source, re.MULTILINE) is None
    assert (
        "from organs.D_Execution.organs.distributed_message_janitor import DistributedMessageJanitor"
        in distributed_source
    )
    assert "from organs.D_Immunity.organs.persistent_rate_limiter import " in distributed_source
    assert "from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope" in distributed_source
