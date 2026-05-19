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
# Test Vision Lifecycle ≡ Test
# 内涵 ≝ {Test, Vision, Lifecycle}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVisionLifecycle)}
# 功能 ⊢ {Test_Vision, Vision_Lifecycle, Lifecycle_Init}
# =============================================================================

import asyncio
from collections.abc import Callable
from importlib import import_module
from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.integration.bootstrap import ensure_project_root_on_sys_path

PROJECT_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

Router = import_module("nucleus.Z_Microkernel.organs.uri_router").Router

_VISION_AUDIT_ERRORS = (
    asyncio.CancelledError,
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_VISION_AUDIT_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "asyncio",
    "builtins",
    "nucleus",
    "organs",
    "sqlite3",
)


def _is_supported_vision_audit_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _VISION_AUDIT_SUPPORTED_ERROR_MODULE_PREFIXES
    )


async def _audit_route(
    step_message: str,
    failure_label: str,
    uri: str,
    payload: dict[str, object],
    result_formatter: Callable[[object], str],
) -> None:
    print(step_message)
    try:
        result = await Router.call(uri, payload)
    except _VISION_AUDIT_ERRORS as exc:
        if not _is_supported_vision_audit_error(exc):
            raise
        print(f"❌ {failure_label} Audit Failed: {exc}")
        return
    print(result_formatter(result))


async def audit_vision_lifecycle():
    print("🚀 Auditing Vision Lifecycle...")

    # 1. Test Router direct call (Internal path)
    await _audit_route(
        "Step 1: Testing Internal Router Call...",
        "Router",
        "bos://execution/vision/submit",
        {"objective": "Audit Test: Create a file named audit_success.txt", "priority": "P2"},
        lambda res: f"Router Result: {res}",
    )

    # 2. Test Economy integration
    await _audit_route(
        "\nStep 2: Testing Economy/Balance...",
        "Economy",
        "bos://economy/ledger/balance",
        {"account": "system"},
        lambda balance: f"Economy Balance: {balance}",
    )

    # 3. Test Memory integration
    await _audit_route(
        "\nStep 3: Testing FactGraph Query...",
        "Memory",
        "bos://memory/fact/query",
        {"pred": "implements"},
        lambda facts: (
            f"FactGraph Count: {len(facts.get('results', [])) if isinstance(facts, dict) else 0}"
        ),
    )

    # 4. Test Gateway P2P Query route
    await _audit_route(
        "\nStep 4: Testing Gateway P2P Query Route...",
        "P2P Query",
        "bos://gateway/p2p/query_facts",
        {"sub": "SharedBrain"},
        lambda res: f"P2P Query Result: {res}",
    )


if __name__ == "__main__":
    asyncio.run(audit_vision_lifecycle())
