from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Security seam regression coverage for extension loading and validation.
Authority: tests/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Extension Loader Security ≡ Test
# 内涵 ≝ {Test, Extension, Loader, Security}
# 外延 ≝ {e | e ∈ D-Extension ∧ implements(e, TestExtensionLoaderSecurity)}
# 功能 ⊢ {Test_Extension, Extension_Loader, Loader_Init}
# =============================================================================



from organs.D_Extension.organs.core import extension_loader as loader_module
from organs.D_Immunity.organs.extension_security_validator import (
    ExtensionSecurityValidator,
)


def test_extension_loader_fallback_security_scan_fail_closes_on_exec(tmp_path, monkeypatch) -> None:
    def _raise_import_error() -> tuple[type[object], type[object], object]:
        msg = "validator unavailable"
        raise ImportError(msg)

    monkeypatch.setattr(loader_module, "_load_security_validator_components", _raise_import_error)

    extension_dir = tmp_path / "dangerous-extension"
    extension_dir.mkdir()
    (extension_dir / "extension.yaml").write_text("name: dangerous\nversion: 1.0.0\n", encoding="utf-8")
    (extension_dir / "main.py").write_text("exec('print(1)')\n", encoding="utf-8")

    loader = loader_module.ExtensionLoader()
    report = loader._perform_security_validation(extension_dir)

    assert report.passed is False
    assert report.threat_level == 4
    assert any("exec()" in finding.message for finding in report.findings)


def test_extension_security_validator_flags_dynamic_import_builtin_calls(tmp_path) -> None:
    extension_dir = tmp_path / "validator-extension"
    extension_dir.mkdir()
    (extension_dir / "extension.yaml").write_text("name: validator\nversion: 1.0.0\n", encoding="utf-8")
    (extension_dir / "main.py").write_text("module = __import__('math')\n", encoding="utf-8")

    report = ExtensionSecurityValidator().validate(extension_dir)

    assert report.passed is False
    assert any("__import__" in finding.message or "__import__" in finding.snippet for finding in report.findings)
