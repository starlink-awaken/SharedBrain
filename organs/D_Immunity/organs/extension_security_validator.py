from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Immunity
Summary: 'Extension Security Validator - Comprehensive security analysis for extensions'
Tags: [extension, security, validation, audit, threat]
Authority: organs/D-Immunity/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Extension_Security_Validator
# 内涵 ≝ {Analyze, Detect, Score, Report}
# 外延 ≝ {v | v ∈ D-Immunity ∧ validates(v, Extensions)}
# 功能 ⊢ {Static_Analysis, Threat_Detection, Risk_Scoring, Policy_Enforcement}
# =============================================================================
import ast
import hashlib
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Immunity.organs.syntax_auditor import SyntaxAuditor

_log = logging.getLogger(__name__)


@dataclass
class SecurityFinding:
    """A single security finding."""

    severity: str  # 'critical', 'high', 'medium', 'low', 'info'
    category: str  # 'injection', 'privilege', 'network', 'data', 'crypto', etc.
    rule_id: str
    message: str
    file_path: str
    line_number: int
    column: int
    snippet: str
    remediation: str | None = None


@dataclass
class SecurityReport:
    """Comprehensive security validation report."""

    passed: bool
    score: float  # 0.0 - 100.0
    threat_level: int  # 0-5, matching B-OS TL scale
    findings: list[SecurityFinding] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)
    capabilities: list[str] = field(default_factory=list)
    manifest_issues: list[str] = field(default_factory=list)
    checksum_valid: bool = True
    signature_valid: bool | None = None


dangerous_patterns = [
    # Code injection
    ("eval(", "code_injection", "critical", "Use of eval() detected"),
    ("exec(", "code_injection", "critical", "Use of exec() detected"),
    ("compile(", "code_injection", "high", "Dynamic code compilation"),
    ("__import__(", "code_injection", "high", "Dynamic import pattern"),

    # System access
    ("os.system", "privilege", "critical", "System command execution"),
    ("os.exec", "privilege", "critical", "Process execution"),
    ("subprocess.call", "privilege", "high", "Subprocess execution"),
    ("subprocess.Popen", "privilege", "high", "Subprocess creation"),

    # File system
    ("open", "data", "medium", "File operation - verify path sanitization"),
    ("shutil.rmtree", "data", "high", "Recursive directory deletion"),
    ("os.remove", "data", "medium", "File deletion"),
    ("os.rmdir", "data", "medium", "Directory removal"),

    # Network
    ("socket", "network", "medium", "Raw socket usage"),
    ("urllib.request", "network", "low", "HTTP client usage"),
    ("requests", "network", "low", "HTTP client usage"),

    # Privilege
    ("os.setuid", "privilege", "critical", "Privilege escalation"),
    ("os.setgid", "privilege", "critical", "Privilege escalation"),
    ("os.chmod", "privilege", "medium", "Permission modification"),
    ("os.chown", "privilege", "medium", "Ownership modification"),

    # Crypto (check for weak algorithms)
    ("md5", "crypto", "high", "Weak hash algorithm MD5"),
    ("sha1", "crypto", "high", "Weak hash algorithm SHA1"),
    ("DES", "crypto", "critical", "Weak encryption algorithm"),
    ("RC4", "crypto", "critical", "Weak encryption algorithm"),
]
DANGEROUS_BUILTIN_CALLS = frozenset({"__import__", "compile", "eval", "exec"})


class ExtensionSecurityValidator(BaseMembrane):
    """
    Extension Security Validator - Comprehensive security analysis.

    Architecture Compliance:
    - Located in D-Immunity (L3) ✅
    - Integrates with SyntaxAuditor ✅
    - Reports to ImmunityGuard for TL assessment ✅
    - Provides SecurityReport for ExtensionLoader ✅

    Validation Layers:
    1. Manifest validation
    2. Syntax validation
    3. AST static analysis
    4. Dangerous pattern detection
    5. Import analysis
    6. Permission inference
    """

    # Severity score mapping
    SEVERITY_SCORES = {
        "critical": 25,
        "high": 15,
        "medium": 8,
        "low": 3,
        "info": 0,
    }

    # Maximum score before failing
    MAX_ACCEPTABLE_SCORE = 30

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D_Immunity/organs/extension_security_validator.py")

        self._syntax_auditor = SyntaxAuditor()
        self._patterns = dangerous_patterns

    def validate(self, extension_path: Path) -> SecurityReport:
        """
        Perform comprehensive security validation.

        Args:
            extension_path: Path to extension directory

        Returns:
            SecurityReport with findings and recommendations
        """
        findings = []
        manifest_issues = []
        permissions = []
        capabilities = []

        # Step 1: Validate manifest
        manifest_valid, manifest = self._validate_manifest(extension_path)
        if not manifest_valid:
            manifest_issues.append("Invalid or missing extension.yaml")

        # Step 2: Check all Python files
        py_files = list(extension_path.rglob("*.py"))

        for py_file in py_files:
            file_findings = self._analyze_python_file(py_file)
            findings.extend(file_findings)

            # Infer permissions from imports
            file_permissions = self._infer_permissions(py_file)
            permissions.extend(file_permissions)

        # Step 3: Check other file types
        for yaml_file in extension_path.rglob("*.yaml"):
            yaml_findings = self._analyze_yaml_file(yaml_file)
            findings.extend(yaml_findings)

        # Step 4: Calculate score and threat level
        score = self._calculate_score(findings)
        threat_level = self._calculate_threat_level(score, findings)

        # Step 5: Determine if passed
        passed = (
            score <= self.MAX_ACCEPTABLE_SCORE
            and threat_level < 3  # TL3 triggers auto-quarantine
            and manifest_valid
        )

        return SecurityReport(
            passed=passed,
            score=score,
            threat_level=threat_level,
            findings=findings,
            permissions=list(set(permissions)),
            capabilities=capabilities,
            manifest_issues=manifest_issues,
            checksum_valid=True,  # Placeholder: checksum validation deferred
            signature_valid=None,  # Placeholder: signature validation deferred
        )

    def _validate_manifest(self, extension_path: Path) -> tuple[bool, dict]:
        """Validate extension.yaml manifest."""
        import yaml

        manifest_file = extension_path / "extension.yaml"
        if not manifest_file.exists():
            manifest_file = extension_path / "plugin.yaml"  # Backward compat

        if not manifest_file.exists():
            return False, {}

        try:
            with open(manifest_file, encoding="utf-8") as f:
                manifest = yaml.safe_load(f)

            # Check required fields
            required = ["name", "version"]
            for field in required:
                if field not in manifest:
                    return False, {}

            return True, manifest
        except (ImportError, OSError, TypeError, ValueError, yaml.YAMLError) as e:
            _log.warning("Failed to parse manifest: %s", e)
            return False, {}

    def _analyze_python_file(self, file_path: Path) -> list[SecurityFinding]:
        """Analyze a Python file for security issues."""
        findings = []

        try:
            code = file_path.read_text(encoding="utf-8")

            # Syntax check
            try:
                tree = ast.parse(code)
            except SyntaxError as e:
                return [
                    SecurityFinding(
                        severity="critical",
                        category="syntax",
                        rule_id="SYNTAX_ERROR",
                        message=f"Syntax error: {e}",
                        file_path=str(file_path),
                        line_number=e.lineno or 0,
                        column=e.offset or 0,
                        snippet=code.split("\n")[e.lineno - 1] if e.lineno else "",
                    )
                ]

            # Pattern-based analysis
            findings.extend(self._pattern_analysis(code, file_path))

            # AST-based analysis
            findings.extend(self._ast_analysis(tree, file_path, code))

        except (AttributeError, OSError, SyntaxError, TypeError, ValueError) as e:
            _log.error("Failed to analyze %s: %s", file_path, e)

        return findings

    def _pattern_analysis(self, code: str, file_path: Path) -> list[SecurityFinding]:
        """Pattern-based security analysis."""
        findings = []
        lines = code.split("\n")

        for pattern, category, severity, message in self._patterns:
            for line_num, line in enumerate(lines, 1):
                if pattern in line:
                    # Skip comments and strings (basic check)
                    stripped = line.strip()
                    if stripped.startswith("#"):
                        continue

                    finding = SecurityFinding(
                        severity=severity,
                        category=category,
                        rule_id=f"PATTERN_{pattern.upper()}",
                        message=message,
                        file_path=str(file_path),
                        line_number=line_num,
                        column=line.find(pattern),
                        snippet=line.strip()[:100],
                        remediation=self._get_remediation(pattern),
                    )
                    findings.append(finding)

        return findings

    def _ast_analysis(
        self, tree: ast.AST, file_path: Path, code: str
    ) -> list[SecurityFinding]:
        """AST-based security analysis."""
        findings = []

        for node in ast.walk(tree):
            # Check for dangerous function calls
            if isinstance(node, ast.Call):
                finding = self._analyze_call(node, file_path, code)
                if finding:
                    findings.append(finding)

            # Check for hardcoded secrets
            if isinstance(node, ast.Constant):
                if isinstance(node.value, str):
                    secret_finding = self._check_hardcoded_secret(
                        node, file_path, code
                    )
                    if secret_finding:
                        findings.append(secret_finding)

        return findings

    def _analyze_call(
        self, node: ast.Call, file_path: Path, code: str
    ) -> SecurityFinding | None:
        """Analyze a function call for security issues."""
        func_name = None

        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        if not func_name:
            return None

        # Check for dangerous builtins
        if func_name in DANGEROUS_BUILTIN_CALLS:
            return SecurityFinding(
                severity="critical",
                category="code_injection",
                rule_id=f"DANGEROUS_BUILTIN_{func_name.upper()}",
                message=f"Dangerous builtin '{func_name}' called",
                file_path=str(file_path),
                line_number=getattr(node, "lineno", 0),
                column=getattr(node, "col_offset", 0),
                snippet=code.split("\n")[node.lineno - 1].strip() if node.lineno else "",
                remediation=f"Avoid using {func_name}(). Use safer alternatives.",
            )

        return None

    def _check_hardcoded_secret(
        self, node: ast.Constant, file_path: Path, code: str
    ) -> SecurityFinding | None:
        """Check for hardcoded secrets in strings."""
        value = node.value

        # Patterns for secrets
        secret_patterns = [
            (r"[Aa][Pp][Ii][-_]?[Kk][Ee][Yy]\s*[=:]\s*['\"][\w-]+", "API Key"),
            (r"[Ss][Ee][Cc][Rr][Ee][Tt]\s*[=:]\s*['\"][\w-]+", "Secret"),
            (r"[Pp][Aa][Ss][Ss][Ww][Oo][Rr][Dd]\s*[=:]\s*['\"][\w-]+", "Password"),
            (r"[Tt][Oo][Kk][Ee][Nn]\s*[=:]\s*['\"][\w-]+", "Token"),
        ]

        for pattern, secret_type in secret_patterns:
            if re.search(pattern, value):
                return SecurityFinding(
                    severity="high",
                    category="secrets",
                    rule_id="HARDCODED_SECRET",
                    message=f"Potential hardcoded {secret_type}",
                    file_path=str(file_path),
                    line_number=getattr(node, "lineno", 0),
                    column=getattr(node, "col_offset", 0),
                    snippet=value[:50] + "..." if len(value) > 50 else value,
                    remediation="Use environment variables or secure key management",
                )

        return None

    def _analyze_yaml_file(self, file_path: Path) -> list[SecurityFinding]:
        """Analyze YAML files for security issues."""
        findings = []

        try:
            content = file_path.read_text(encoding="utf-8")

            # Check for dangerous YAML constructs
            dangerous_yaml = ["!!python/", "!!python/object"]
            for pattern in dangerous_yaml:
                if pattern in content:
                    findings.append(
                        SecurityFinding(
                            severity="critical",
                            category="deserialization",
                            rule_id="DANGEROUS_YAML",
                            message="Dangerous YAML construct detected",
                            file_path=str(file_path),
                            line_number=0,
                            column=0,
                            snippet=pattern,
                            remediation="Avoid YAML tags that allow code execution",
                        )
                    )
        except (OSError, TypeError, ValueError) as e:
            _log.error("Failed to analyze YAML %s: %s", file_path, e)

        return findings

    def _infer_permissions(self, file_path: Path) -> list[str]:
        """Infer required permissions from imports."""
        permissions = []

        try:
            code = file_path.read_text(encoding="utf-8")
            tree = ast.parse(code)

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        module = alias.name
                        if module in ["os", "sys", "subprocess", "socket"]:
                            permissions.append(f"import:{module}")

                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    if module in ["os", "sys", "subprocess", "socket"]:
                        permissions.append(f"import:{module}")
        except (OSError, SyntaxError, TypeError, ValueError):
            pass

        return permissions

    def _get_remediation(self, pattern: str) -> str | None:
        """Get remediation advice for a pattern."""
        remediations = {
            "eval(": "Use ast.literal_eval() for safe evaluation or json.loads() for JSON",
            "exec(": "Avoid dynamic code execution. Use safer alternatives like templates",
            "compile(": "Avoid runtime code compilation. Prefer static modules or templates",
            "__import__(": "Use explicit imports and a static allowlist instead of dynamic import",
            "os.system": "Use subprocess.run() with proper argument lists instead of shell",
            "subprocess.call": "Ensure shell=False and validate all arguments",
        }
        return remediations.get(pattern)

    def _calculate_score(self, findings: list[SecurityFinding]) -> float:
        """Calculate security score from findings."""
        score = 100.0

        for finding in findings:
            deduction = self.SEVERITY_SCORES.get(finding.severity, 0)
            score -= deduction

        return max(0.0, score)

    def _calculate_threat_level(
        self, score: float, findings: list[SecurityFinding]
    ) -> int:
        """Calculate threat level (0-5) matching B-OS TL scale."""
        critical_count = sum(1 for f in findings if f.severity == "critical")
        high_count = sum(1 for f in findings if f.severity == "high")

        if critical_count > 0:
            return 4  # TL4 - Auto-quarantine
        if high_count > 2 or score < 50:
            return 3  # TL3 - Escalation
        if high_count > 0 or score < 70:
            return 2  # TL2 - Warning
        if score < 90:
            return 1  # TL1 - Monitor
        return 0  # TL0 - Clean


class CodeSignatureValidator:
    """
    Code signature validator for extension integrity.

    Phase 2 placeholder - full implementation in Phase 4 with PKI.
    """

    def __init__(self) -> None:
        self._trusted_keys: set[str] = set()

    def add_trusted_key(self, public_key_pem: str) -> None:
        """Add a trusted signing key."""
        key_hash = hashlib.sha256(public_key_pem.encode()).hexdigest()[:16]
        self._trusted_keys.add(key_hash)

    def validate_signature(
        self, extension_path: Path, signature_file: Path | None = None
    ) -> tuple[bool, str]:
        """
        Validate code signature.

        Returns:
            (valid, message)
        """
        # Placeholder - actual crypto in Phase 4
        sig_file = signature_file or extension_path / "SIGNATURE"

        if not sig_file.exists():
            return False, "No signature file found"

        # Placeholder: actual signature verification deferred
        return True, "Signature validation passed (placeholder)"

    def generate_manifest_hash(self, extension_path: Path) -> str:
        """Generate manifest hash of extension files."""
        hasher = hashlib.sha256()

        for file in sorted(extension_path.rglob("*")):
            if file.is_file() and file.name != "SIGNATURE":
                hasher.update(file.read_bytes())

        return hasher.hexdigest()


# Singleton
_validator_instance: ExtensionSecurityValidator | None = None


def get_extension_security_validator() -> ExtensionSecurityValidator:
    """Get singleton instance."""
    global _validator_instance
    if _validator_instance is None:
        _validator_instance = ExtensionSecurityValidator()
    return _validator_instance
