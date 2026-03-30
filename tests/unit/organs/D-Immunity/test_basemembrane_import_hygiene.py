# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]

TARGETS = (
    "tests/unit/organs/D-Immunity/test_m2_security_reliability.py",
    "tests/unit/organs/D-Immunity/test_phagocyte_audit.py",
)

LEGACY_MODULES = (
    "nucleus.Z_Microkernel.gateways.base_membrane",
    "nucleus.Z_Microkernel.membrane.base_membrane",
)

CANONICAL_MODULE = "nucleus.Z_Microkernel.organs.base_membrane"


def test_dimmunity_targeted_tests_use_canonical_basemembrane_imports() -> None:
    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        for legacy_module in LEGACY_MODULES:
            assert legacy_module not in contents, (
                f"{relative_path} still uses legacy BaseMembrane path: {legacy_module}"
            )
        assert CANONICAL_MODULE in contents, (
            f"{relative_path} should use canonical BaseMembrane path"
        )
