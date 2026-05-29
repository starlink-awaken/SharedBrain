# ---
# Type: Test
# Status: ACTIVE
# Version: 1.0.0
# Owner: "@Copilot"
# Layer: tests/unit
# Summary: Guardrails for ARCH-002 business-logic detection heuristics.
# Authority: docs/20-architecture/40-vnext-layer-model.md
# ---
from __future__ import annotations

from pathlib import Path
from textwrap import dedent

from bin.devtools.governance.architecture_compliance import BusinessLogicDetector


def _write_microkernel_file(tmp_path: Path, relative_path: str, content: str) -> None:
    file_path = tmp_path / relative_path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(dedent(content), encoding="utf-8")


def test_microkernel_asyncio_create_task_is_not_flagged(tmp_path: Path) -> None:
    _write_microkernel_file(
        tmp_path,
        "nucleus/Z-Microkernel/infrastructure/sample.py",
        """
        import asyncio

        async def run(worker) -> None:
            asyncio.create_task(worker.start())
        """,
    )

    violations = BusinessLogicDetector(str(tmp_path)).check_microkernel_isolation()

    assert violations == []


def test_microkernel_loop_create_task_is_not_flagged(tmp_path: Path) -> None:
    _write_microkernel_file(
        tmp_path,
        "nucleus/Z-Microkernel/infrastructure/sample.py",
        """
        import asyncio

        async def run(coro) -> None:
            loop = asyncio.get_running_loop()
            loop.create_task(coro)
        """,
    )

    violations = BusinessLogicDetector(str(tmp_path)).check_microkernel_isolation()

    assert violations == []


def test_microkernel_direct_create_task_call_is_flagged(tmp_path: Path) -> None:
    _write_microkernel_file(
        tmp_path,
        "nucleus/Z-Microkernel/infrastructure/sample.py",
        """
        def run(payload) -> None:
            create_task(payload)
        """,
    )

    violations = BusinessLogicDetector(str(tmp_path)).check_microkernel_isolation()

    assert len(violations) == 1
    assert violations[0].rule_id == "ARCH-002"
    assert "create_task" in violations[0].message
