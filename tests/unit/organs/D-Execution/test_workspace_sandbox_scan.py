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
# Test Workspace Sandbox Scan ≡ Test
# 内涵 ≝ {Test, Workspace, Sandbox, Scan}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkspaceSandboxScan)}
# 功能 ⊢ {Test_Workspace, Workspace_Sandbox, Sandbox_Init}
# =============================================================================

"""
Tests for workspace_sandbox.scan_input_file_content() and _DANGEROUS_PATTERNS.

Coverage targets (Wave 1/2):
  - Each of the 10 dangerous byte patterns is detected
  - Safe content passes through without rejection
  - Empty file is treated as safe
  - Unicode-only content passes through
  - File exceeding _SCAN_SIZE_LIMIT is rejected
  - Unreadable file returns (False, reason)
  - WorkspaceSandbox.enter() auto-invokes content scan on copied files
"""

import sys
from pathlib import Path

import pytest

# ── path bootstrap ────────────────────────────────────────────
_ORGAN_PATH = Path(__file__).parent.parent.parent.parent.parent / "organs/D-Execution/organs"
if str(_ORGAN_PATH) not in sys.path:
    sys.path.insert(0, str(_ORGAN_PATH))

from workspace_sandbox import (
    _DANGEROUS_PATTERNS,
    _SCAN_SIZE_LIMIT,
    SandboxSecurityError,
    WorkspaceSandbox,
    scan_input_file_content,
)

# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def _write_file(path: Path, content: bytes) -> str:
    path.write_bytes(content)
    return str(path)


# ═══════════════════════════════════════════════════════════════
# Module-level function: scan_input_file_content
# ═══════════════════════════════════════════════════════════════

class TestScanInputFileContent:
    """scan_input_file_content(file_path) → (bool, str)."""

    # ── safe content ────────────────────────────────────────

    def test_safe_content_returns_true_ok(self, tmp_path):
        f = _write_file(tmp_path / "safe.py", b"x = 1 + 2\nprint(x)\n")
        ok, reason = scan_input_file_content(f)
        assert ok is True
        assert reason == "ok"

    def test_empty_file_is_safe(self, tmp_path):
        f = _write_file(tmp_path / "empty.txt", b"")
        ok, _ = scan_input_file_content(f)
        assert ok is True

    def test_unicode_content_is_safe(self, tmp_path):
        f = _write_file(tmp_path / "unicode.txt", "日本語テキスト\n안녕하세요\n".encode())
        ok, _ = scan_input_file_content(f)
        assert ok is True

    def test_plain_import_statement_is_safe(self, tmp_path):
        # "import subprocess" is dangerous but "import os" is NOT in patterns
        f = _write_file(tmp_path / "safe_import.py", b"import os\nimport json\n")
        ok, _ = scan_input_file_content(f)
        assert ok is True

    # ── dangerous patterns ──────────────────────────────────

    @pytest.mark.parametrize("pattern", _DANGEROUS_PATTERNS)
    def test_each_dangerous_pattern_is_detected(self, tmp_path, pattern):
        content = b"some preamble\n" + pattern + b"\nsome suffix\n"
        f = _write_file(tmp_path / "dangerous.py", content)
        ok, reason = scan_input_file_content(f)
        assert ok is False, f"Pattern {pattern!r} should be detected"
        assert "dangerous pattern" in reason

    def test_import_subprocess_detected(self, tmp_path):
        f = _write_file(tmp_path / "sub.py", b"import subprocess\nsubprocess.run(['ls'])\n")
        ok, reason = scan_input_file_content(f)
        assert ok is False
        assert "subprocess" in reason or "dangerous" in reason

    def test_eval_detected(self, tmp_path):
        f = _write_file(tmp_path / "eval.py", b"result = eval('1+2')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_exec_detected(self, tmp_path):
        f = _write_file(tmp_path / "exec.py", b"exec('import os')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_dunder_import_detected(self, tmp_path):
        f = _write_file(tmp_path / "dunder.py", b"m = __import__('os')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_open_etc_detected(self, tmp_path):
        f = _write_file(tmp_path / "open_etc.py", b"open('/etc/passwd', 'r')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_open_proc_detected(self, tmp_path):
        f = _write_file(tmp_path / "open_proc.py", b"open('/proc/self/mem')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_bin_sh_detected(self, tmp_path):
        f = _write_file(tmp_path / "shell.py", b"os.system('/bin/sh -c ls')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_bin_bash_detected(self, tmp_path):
        f = _write_file(tmp_path / "bash.py", b"subprocess.Popen(['/bin/bash'])\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_socket_connect_detected(self, tmp_path):
        f = _write_file(tmp_path / "sock.py", b"s.socket.connect(('evil.com', 80))\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    def test_os_dot_detected(self, tmp_path):
        f = _write_file(tmp_path / "osexec.py", b"import os; os.system('ls')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False

    # ── edge cases ──────────────────────────────────────────

    def test_file_too_large_is_rejected(self, tmp_path):
        large_file = tmp_path / "large.bin"
        large_file.write_bytes(b"A" * (_SCAN_SIZE_LIMIT + 1))
        ok, reason = scan_input_file_content(str(large_file))
        assert ok is False
        assert "too large" in reason

    def test_nonexistent_file_returns_false(self):
        ok, reason = scan_input_file_content("/nonexistent/path/file.txt")
        assert ok is False
        assert "cannot read" in reason or "No such" in reason or len(reason) > 0

    def test_dangerous_pattern_anywhere_in_file_is_caught(self, tmp_path):
        """Pattern deep inside file (not just at start) must still be caught."""
        safe_preamble = b"x = 1\n" * 500  # 3 KB of safe content
        dangerous = b"eval("
        f = _write_file(tmp_path / "deep.py", safe_preamble + dangerous + b"'1+1')\n")
        ok, _ = scan_input_file_content(f)
        assert ok is False


# ═══════════════════════════════════════════════════════════════
# Dangerous patterns list — structural assertions
# ═══════════════════════════════════════════════════════════════

class TestDangerousPatternsStructure:
    """_DANGEROUS_PATTERNS should contain exactly 10 byte patterns."""

    def test_patterns_is_list_of_bytes(self):
        assert isinstance(_DANGEROUS_PATTERNS, list)
        for p in _DANGEROUS_PATTERNS:
            assert isinstance(p, bytes), f"Pattern {p!r} is not bytes"

    def test_exactly_ten_patterns(self):
        assert len(_DANGEROUS_PATTERNS) == 10, (
            f"Expected 10 patterns, got {len(_DANGEROUS_PATTERNS)}: {_DANGEROUS_PATTERNS}"
        )

    def test_no_duplicate_patterns(self):
        assert len(_DANGEROUS_PATTERNS) == len(set(_DANGEROUS_PATTERNS))


# ═══════════════════════════════════════════════════════════════
# WorkspaceSandbox.enter() auto-scan integration
# ═══════════════════════════════════════════════════════════════

class TestSandboxEnterAutoScan:
    """enter() must automatically scan copied (non-symlinked) files."""

    @pytest.fixture
    def master_dir(self, tmp_path):
        master = tmp_path / "master" / "ws-001"
        master.mkdir(parents=True)
        return master

    @pytest.fixture
    def sandbox_root(self, tmp_path):
        root = tmp_path / "sandboxes"
        root.mkdir()
        return root

    def _make_sandbox(self, master_dir, sandbox_root):
        return WorkspaceSandbox(
            agent_id="agent-test",
            task_id="task-001",
            master_path=master_dir,
            base_workspace_dir=sandbox_root / "private",
            base_staging_dir=sandbox_root / "staging",
        )

    def test_enter_succeeds_on_safe_master(self, master_dir, sandbox_root):
        (master_dir / "input.py").write_bytes(b"x = 42\n")
        (master_dir / "input.py").chmod(0o644)  # writable → will be copied

        sb = self._make_sandbox(master_dir, sandbox_root)
        sb.enter()  # should not raise
        sb.cleanup()

    def test_enter_raises_on_dangerous_master_file(self, master_dir, sandbox_root):
        dangerous = master_dir / "malicious.py"
        dangerous.write_bytes(b"exec('import os; os.system(\"rm -rf /\")')\n")
        dangerous.chmod(0o644)  # writable → will be copied → scanned

        sb = self._make_sandbox(master_dir, sandbox_root)
        with pytest.raises(SandboxSecurityError):
            sb.enter()

    def test_scan_input_content_method_delegates_to_module_function(self, master_dir, sandbox_root):
        """WorkspaceSandbox._scan_input_content delegates to module scan_input_file_content."""
        sb = self._make_sandbox(master_dir, sandbox_root)

        safe_file = master_dir / "data.txt"
        safe_file.write_bytes(b"hello world")

        ok, reason = sb._scan_input_content(str(safe_file))
        assert ok is True

    def test_context_manager_enter_auto_scans(self, master_dir, sandbox_root):
        """__enter__ should trigger the same auto-scan as enter()."""
        (master_dir / "safe.txt").write_bytes(b"safe content")
        sb = self._make_sandbox(master_dir, sandbox_root)
        with sb:
            pass  # should not raise
