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
# Test Stub Scanner Exception Governance ≡ Test
# 内涵 ≝ {Test, Stub, Scanner, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStubScannerExceptionGovernance)}
# 功能 ⊢ {Test_Stub, Stub_Scanner, Scanner_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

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
