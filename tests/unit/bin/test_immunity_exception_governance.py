# ---
# domain: bin
# layer: test
# status: active
# ---
from __future__ import annotations

from unittest.mock import patch

import pytest

from bin.bos_cli.immunity import EXIT_OK, handle_immunity_doctor


class ExternalFilesystemsReadError(OSError):
    """OSError raised by an external filesystem hook."""


def test_handle_immunity_doctor_propagates_external_os_error() -> None:
    with (
        patch("platform.system", return_value="Linux"),
        patch("os.path.exists", return_value=True),
        patch("os.access", return_value=True),
        patch("builtins.open", side_effect=ExternalFilesystemsReadError("proc boom")),
        pytest.raises(ExternalFilesystemsReadError, match="proc boom"),
    ):
        handle_immunity_doctor(args=None)


def test_handle_immunity_doctor_wraps_supported_os_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with (
        patch("platform.system", return_value="Linux"),
        patch("os.path.exists", return_value=True),
        patch("os.access", return_value=True),
        patch("builtins.open", side_effect=OSError("proc missing")),
    ):
        result = handle_immunity_doctor(args=None)

    output = capsys.readouterr().out
    assert result == EXIT_OK
    assert "Failed to check /proc/filesystems: proc missing" in output
