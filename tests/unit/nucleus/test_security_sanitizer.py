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
# Test Security Sanitizer ≡ Test
# 内涵 ≝ {Test, Security, Sanitizer}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSecuritySanitizer)}
# 功能 ⊢ {Test_Security, Security_Sanitizer, Sanitizer_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.infrastructure.security_sanitizer import SecuritySanitizer


@pytest.fixture
def sanitizer():
    return SecuritySanitizer()

def test_sanitizer_allows_safe_code(sanitizer):
    """Verify that safe code passes the sanitizer."""
    safe_code = "def add(a, b): return a + b"
    assert sanitizer.analyze(safe_code) is True

def test_sanitizer_blocks_eval(sanitizer):
    """Verify that eval() is blocked."""
    evil_code = "eval('os.system(\"rm -rf /\")')"
    result, reason = sanitizer.analyze_with_reason(evil_code)
    assert result is False
    assert "eval" in reason

def test_sanitizer_blocks_exec(sanitizer):
    """Verify that exec() is blocked."""
    evil_code = "exec('import os')"
    result, reason = sanitizer.analyze_with_reason(evil_code)
    assert result is False
    assert "exec" in reason

def test_sanitizer_blocks_dangerous_imports(sanitizer):
    """Verify that dangerous imports are blocked."""
    evil_code = "import subprocess; subprocess.call(['ls'])"
    result, reason = sanitizer.analyze_with_reason(evil_code)
    assert result is False
    assert "subprocess" in reason

def test_sanitizer_blocks_os_system(sanitizer):
    """Verify that os.system is blocked."""
    evil_code = "import os; os.system('ls')"
    result, reason = sanitizer.analyze_with_reason(evil_code)
    assert result is False
    assert "os.system" in reason

def test_sanitizer_blocks_import_from(sanitizer):
    """Verify that from subprocess import ... is blocked."""
    evil_code = "from subprocess import Popen"
    assert sanitizer.analyze(evil_code) is False

def test_sanitizer_blocks_compile(sanitizer):
    """Verify that compile() is blocked."""
    evil_code = "compile('1+1', '', 'eval')"
    assert sanitizer.analyze(evil_code) is False

def test_sanitizer_handles_deep_attributes(sanitizer):
    """Verify that deep attribute paths are checked."""
    evil_code = "os.path.os.system('ls')"
    assert sanitizer.analyze(evil_code) is False

def test_sanitizer_handles_syntax_error(sanitizer):
    """Verify handling of invalid python syntax."""
    bad_code = "if x:"
    result, reason = sanitizer.analyze_with_reason(bad_code)
    assert result is False
    assert "Syntax Error" in reason
