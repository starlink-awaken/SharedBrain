# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

from bin import metadata_audit


def test_metadata_audit_accepts_organs_base_membrane_path_only(tmp_path: Path) -> None:
    allowed = tmp_path / "allowed.py"
    allowed.write_text(
        "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane\n",
        encoding="utf-8",
    )

    legacy_membrane = tmp_path / "legacy_membrane.py"
    legacy_membrane.write_text(
        "from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane\n",
        encoding="utf-8",
    )

    legacy_gateways = tmp_path / "legacy_gateways.py"
    legacy_gateways.write_text(
        "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane\n",
        encoding="utf-8",
    )

    violations = metadata_audit.check_non_canonical_membrane_imports([str(tmp_path)])

    assert not any("allowed.py" in violation for violation in violations)
    assert any("legacy_membrane.py" in violation for violation in violations)
    assert any("legacy_gateways.py" in violation for violation in violations)


def test_metadata_audit_allows_documented_root_worker_entrypoint(monkeypatch) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    unauthorized = metadata_audit.scan_root()

    assert all(path.name != "start_worker.py" for path in unauthorized)
