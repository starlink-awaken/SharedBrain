"""
---
Type: Test
Status: ACTIVE
Layer: D-Execution
Summary: Characterization tests for the arena-review seam consumed by ArterialOrchestrator.
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

import ast
import inspect
import textwrap

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator, _build_arena_engine


def test_arena_review_protocol_declares_perform_final_review_contract() -> None:
    """The orchestrator-facing arena contract should live inside D-Execution."""
    from organs.D_Execution.organs.engine.arena_protocol import ArenaReviewProtocol

    signature = inspect.signature(ArenaReviewProtocol.perform_final_review)

    assert list(signature.parameters) == ["self", "vision_id"]


def test_build_arena_engine_factory_does_not_import_bin_devtools() -> None:
    """The arena builder should depend on an execution-layer seam, not bin.devtools."""
    source = textwrap.dedent(inspect.getsource(_build_arena_engine))
    tree = ast.parse(source)
    violations: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if module.startswith("bin.devtools"):
                violations.append(f"line {node.lineno}: from {module} import ...")

    assert not violations, "_build_arena_engine still imports bin.devtools directly:\n" + "\n".join(
        violations
    )


def test_arterial_orchestrator_init_accepts_arena_factory_seam() -> None:
    """ArterialOrchestrator should expose DI for the arena review collaborator."""
    signature = inspect.signature(ArterialOrchestrator.__init__)

    assert "arena_factory" in signature.parameters
