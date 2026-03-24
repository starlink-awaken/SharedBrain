from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = (
    ROOT / "organs/D_Harvest/demo_full_pipeline.py",
    ROOT / "organs/D_Harvest/demo_e2e_pipeline.py",
)


def test_dharvest_demos_use_bootstrap_helper_instead_of_sys_path_insert() -> None:
    for path in TARGETS:
        source = path.read_text(encoding="utf-8")
        assert "ensure_project_root_on_sys_path()" in source, path.as_posix()
        assert "sys.path.insert(" not in source, path.as_posix()
