# ---
# domain: bin
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from bin.devtools.governance.scanners.stub_scanner import scan_file


class ExternalFileReadError(OSError):
    """OSError raised by an external file hook."""


def test_scan_file_propagates_external_os_error(tmp_path) -> None:
    filepath = tmp_path / "demo.py"

    with (
        patch.object(Path, "read_text", side_effect=ExternalFileReadError("read boom")),
        pytest.raises(ExternalFileReadError, match="read boom"),
    ):
        scan_file(filepath)


def test_scan_file_wraps_supported_os_error(tmp_path) -> None:
    filepath = tmp_path / "demo.py"

    with patch.object(Path, "read_text", side_effect=OSError("missing file")):
        assert scan_file(filepath) == []


def test_scan_file_wraps_supported_unicode_error(tmp_path) -> None:
    filepath = tmp_path / "demo.py"

    with patch.object(
        Path,
        "read_text",
        side_effect=UnicodeDecodeError("utf-8", b"\xff", 0, 1, "bad byte"),
    ):
        assert scan_file(filepath) == []
