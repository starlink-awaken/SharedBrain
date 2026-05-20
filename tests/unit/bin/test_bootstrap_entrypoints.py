from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guards bootstrap entrypoints against ad-hoc sys.path patch logic.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bootstrap Entrypoints ≡ Test
# 内涵 ≝ {Test, Bootstrap, Entrypoints}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBootstrapEntrypoints)}
# 功能 ⊢ {Test_Bootstrap, Bootstrap_Entrypoints, Entrypoints_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BIN_ROOT = PROJECT_ROOT / "bin"


def test_cli_main_uses_shared_bootstrap_helper() -> None:
    content = (PROJECT_ROOT / "bin/bos_cli/main.py").read_text(encoding="utf-8")

    assert "ensure_project_root_on_sys_path" in content
    assert "_sys.path.insert" not in content


def test_daemon_shims_use_local_bootstrap_helper() -> None:
    bootstrap = PROJECT_ROOT / "bin/bos_daemon/bootstrap.py"
    assert bootstrap.exists()

    bootstrap_content = bootstrap.read_text(encoding="utf-8")
    assert "def ensure_project_root_on_sys_path" in bootstrap_content

    for relative_path in (
        "bin/bos_daemon/main.py",
        "bin/bos_daemon/swarm_standby.py",
    ):
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "ensure_project_root_on_sys_path" in content, relative_path
        assert "_sys.path.insert" not in content, relative_path


def test_ops_script_uses_local_bootstrap_helper() -> None:
    bootstrap = PROJECT_ROOT / "bin/ops/bootstrap.py"
    assert bootstrap.exists()

    bootstrap_content = bootstrap.read_text(encoding="utf-8")
    assert "def ensure_project_root_on_sys_path" in bootstrap_content

    for relative_path, module_name in (
        ("bin/ops/start_passive_workers.py", "bin.ops.start_passive_workers"),
        ("bin/ops/run_bos.py", "bin.ops.run_bos"),
    ):
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "from bin.ops.bootstrap import ensure_project_root_on_sys_path" in content
        assert f'_runpy.run_module("{module_name}"' in content
        assert "sys.path.append(" not in content
        assert "sys.path.extend(" not in content


def test_bos_assistant_uses_shared_bootstrap_helper() -> None:
    content = (PROJECT_ROOT / "bin/bos_assistant.py").read_text(encoding="utf-8")

    assert "_load_bootstrap_helper" in content
    assert "ensure_project_root_on_sys_path" in content
    assert "sys.path.insert(" not in content
    assert "sys.path.append(" not in content


def test_bos_launcher_uses_portable_python3_shebang() -> None:
    first_line = (PROJECT_ROOT / "bin/bos").read_text(encoding="utf-8").splitlines()[0]

    assert first_line == "#!/usr/bin/env python3"


def test_bin_python_sources_limit_active_sys_path_mutation_to_bootstrap_helpers() -> None:
    allowed_paths = {
        BIN_ROOT / "bos_cli" / "bootstrap.py",
        BIN_ROOT / "bos_daemon" / "bootstrap.py",
        BIN_ROOT / "devtools" / "bootstrap.py",
        BIN_ROOT / "examples" / "bootstrap.py",
        BIN_ROOT / "ops" / "bootstrap.py",
    }

    offenders: list[str] = []
    for path in BIN_ROOT.rglob("*.py"):
        rel_parts = path.relative_to(PROJECT_ROOT).parts
        if any(part.startswith(".") for part in rel_parts):
            continue
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        has_active_sys_path_mutation = any(
            line.lstrip().startswith(("sys.path.insert(", "sys.path.append(")) for line in lines
        )
        if has_active_sys_path_mutation and path not in allowed_paths:
            offenders.append(str(path.relative_to(PROJECT_ROOT)))

    assert not offenders, (
        "Only shared bootstrap helpers may mutate sys.path in bin/. "
        f"Unexpected active sys.path mutations found in: {offenders}"
    )
