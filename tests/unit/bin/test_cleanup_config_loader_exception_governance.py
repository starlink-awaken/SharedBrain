# ---
# domain: bin
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

import pytest

import bin.devtools.architecture.cleanup_package.config_loader as config_loader_mod
from bin.devtools.architecture.cleanup_package.models import Phase


class ExternalOperationLookupError(KeyError):
    """LookupError raised by an external config mapping."""


class ExplodingOperationMapping:
    """Mapping-like object that raises a custom lookup error."""

    def __getitem__(self, key: str) -> str:
        raise ExternalOperationLookupError(f"external missing {key}")

    def get(self, key: str, default: object = None) -> object:
        return default


def _make_loader(tmp_path: Path) -> config_loader_mod.ConfigLoader:
    config_path = tmp_path / "cleanup.yaml"
    config_path.write_text("phases: {}\n", encoding="utf-8")
    return config_loader_mod.ConfigLoader(config_path)


def test_parse_operations_propagates_external_lookup_error_without_logging(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    loader = _make_loader(tmp_path)
    errors: list[str] = []
    monkeypatch.setattr(config_loader_mod._log, "error", lambda message: errors.append(message))

    with pytest.raises(ExternalOperationLookupError, match="external missing operation"):
        loader._parse_operations([ExplodingOperationMapping()], Phase.P0)

    assert errors == []


def test_parse_operations_logs_and_reraises_supported_key_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    loader = _make_loader(tmp_path)
    errors: list[str] = []
    monkeypatch.setattr(config_loader_mod._log, "error", lambda message: errors.append(message))

    with pytest.raises(KeyError, match="operation"):
        loader._parse_operations([{}], Phase.P0)

    assert len(errors) == 1
    assert errors[0].startswith("Failed to parse operation in P0:")
