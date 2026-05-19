from __future__ import annotations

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
# Test Ext Cli ≡ Test
# 内涵 ≝ {Test, Ext, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExtCli)}
# 功能 ⊢ {Test_Ext, Ext_Cli, Cli_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

import argparse
import json
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from bin.bos_cli import ext_cmd


class _FakeVerifier:
    def __init__(
        self,
        *,
        authors: list[SimpleNamespace] | None = None,
        generated_private_key: str = "generated-private-key",
        generated_public_key: str = "generated-public-key",
    ) -> None:
        self._authors = authors or []
        self._generated_private_key = generated_private_key
        self._generated_public_key = generated_public_key
        self.sign_calls: list[tuple[Path, str]] = []
        self.bundle_calls: list[tuple[Path, dict[str, object], list[dict[str, object]]]] = []

    def list_trusted_authors(self, *, min_trust_level: int) -> list[SimpleNamespace]:
        assert min_trust_level == 1
        return self._authors

    def generate_keypair(self, algorithm: str) -> tuple[str, str]:
        assert algorithm == "ed25519"
        return self._generated_private_key, self._generated_public_key

    def sign_extension(self, zip_path: Path, private_key: str) -> Path:
        self.sign_calls.append((zip_path, private_key))
        signature_path = Path(f"{zip_path}.sig")
        signature_path.write_bytes(f"signature:{private_key}".encode())
        return signature_path

    def create_signed_bundle(
        self,
        extension_path: Path,
        manifest: dict[str, object],
        signatures: list[dict[str, object]],
    ) -> Path:
        self.bundle_calls.append((extension_path, manifest, signatures))
        bundle_path = extension_path.with_suffix(".bundle.tar.gz")
        bundle_path.write_text("bundle", encoding="utf-8")
        return bundle_path


def _create_extension_dir(tmp_path: Path) -> Path:
    ext_dir = tmp_path / "demo-extension"
    ext_dir.mkdir()
    (ext_dir / "manifest.json").write_text(
        json.dumps(
            {
                "id": "demo-extension",
                "name": "Demo Extension",
                "version": "1.2.3",
                "author": "@Tester",
                "capabilities": ["demo"],
            }
        ),
        encoding="utf-8",
    )
    (ext_dir / "processor.py").write_text("print('demo')\n", encoding="utf-8")
    return ext_dir


def test_ext_sign_uses_local_private_key_and_excludes_key_from_archive(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    ext_dir = _create_extension_dir(tmp_path)
    (ext_dir / ".signing_key").write_text("local-private-key", encoding="utf-8")
    verifier = _FakeVerifier()
    monkeypatch.setattr(ext_cmd, "_get_signature_verifier", lambda: verifier)

    ext_cmd.handle_ext_sign(argparse.Namespace(path=str(ext_dir), json=True))

    payload = json.loads(capsys.readouterr().out)
    assert verifier.sign_calls == [(Path(payload["package_path"]), "local-private-key")]
    assert Path(payload["signature_path"]).exists()

    with zipfile.ZipFile(payload["package_path"]) as archive:
        archived_files = set(archive.namelist())

    assert "manifest.json" in archived_files
    assert "processor.py" in archived_files
    assert ".signing_key" not in archived_files


def test_ext_sign_rejects_trusted_author_without_local_private_key(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    ext_dir = _create_extension_dir(tmp_path)
    verifier = _FakeVerifier(
        authors=[SimpleNamespace(display_name="Trusted Author", public_key="public-key-only")]
    )
    monkeypatch.setattr(ext_cmd, "_get_signature_verifier", lambda: verifier)

    with pytest.raises(SystemExit) as excinfo:
        ext_cmd.handle_ext_sign(argparse.Namespace(path=str(ext_dir), json=False))

    assert excinfo.value.code == ext_cmd.EXIT_ERROR
    assert verifier.sign_calls == []
    output = capsys.readouterr().out
    assert "No local .signing_key found" in output
    assert "public key" in output
    assert "placeholder" in output


def test_ext_publish_prepares_local_bundle_and_generates_key(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    ext_dir = _create_extension_dir(tmp_path)
    verifier = _FakeVerifier()
    monkeypatch.setattr(ext_cmd, "_get_signature_verifier", lambda: verifier)

    ext_cmd.handle_ext_publish(argparse.Namespace(path=str(ext_dir), json=True))

    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "prepared"
    assert payload["publish_mode"] == "local_bundle"
    assert payload["remote_publish_supported"] is False
    assert payload["generated_key"] is True
    assert Path(payload["bundle_path"]).exists()
    assert Path(payload["key_file"]).exists()
    assert verifier.sign_calls
    assert len(verifier.bundle_calls) == 1

    bundle_extension_path, bundle_manifest, bundle_signatures = verifier.bundle_calls[0]
    assert bundle_extension_path == Path(payload["package_path"])
    assert bundle_manifest["id"] == "demo-extension"
    assert bundle_signatures[0]["public_key"] == "generated-public-key"

    with zipfile.ZipFile(payload["package_path"]) as archive:
        archived_files = set(archive.namelist())

    assert ".signing_key" not in archived_files


def test_ext_publish_requires_manifest(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    ext_dir = tmp_path / "broken-extension"
    ext_dir.mkdir()
    verifier = _FakeVerifier()
    monkeypatch.setattr(ext_cmd, "_get_signature_verifier", lambda: verifier)

    with pytest.raises(SystemExit) as excinfo:
        ext_cmd.handle_ext_publish(argparse.Namespace(path=str(ext_dir), json=False))

    assert excinfo.value.code == ext_cmd.EXIT_ERROR
    assert verifier.sign_calls == []
    output = capsys.readouterr().out
    assert "manifest" in output
