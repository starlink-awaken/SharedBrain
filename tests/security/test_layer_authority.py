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
# Test Layer Authority ≡ Test
# 内涵 ≝ {Test, Layer, Authority}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLayerAuthority)}
# 功能 ⊢ {Test_Layer, Layer_Authority, Authority_Init}
# =============================================================================

"""
LAYER_AUTHORITY Security Audit

Tests for enforcing layer authority constraints:
1. No upward imports from organs to Z-Core
2. No cross-domain direct imports (must use BOS-URI)
3. BOS-URI protocol adherence check

Target: Zero violations

Authority: nucleus/AGENTS.md - LAYER_AUTHORITY section
"""


import ast
import re
from pathlib import Path

import pytest


class LayerAuthorityAudit:
    """Auditor for LAYER_AUTHORITY compliance."""

    def __init__(self, root: Path):
        self.root = root
        self.violations = []

        # Define layer hierarchy
        self.layers = {
            "Z-Core": {"authority": 1, "path": root / "nucleus" / "Z-Core"},
            "Z-Spore": {"authority": 2, "path": root / "nucleus" / "Z-Spore"},
            "Z-Microkernel": {"authority": 3, "path": root / "nucleus" / "Z-Microkernel"},
            "interfaces": {"authority": 3.5, "path": root / "nucleus" / "interfaces"},
            "organs": {"authority": 5, "path": root / "organs"},
        }

    def check_forbidden_imports(self) -> list[dict]:
        """
        Check Rule 1: No upward imports from organs to Z-Core

        Z-Core (Authority=1) must not import from organs or Z-Microkernel
        Z-Spore (Authority=2) must not import from organs
        Z-Microkernel (Authority=3) must not import from organs
        """
        violations = []

        # Check Z-Core doesn't import organs or Z-Microkernel
        zcore_path = self.layers["Z-Core"]["path"]
        if zcore_path.exists():
            for py_file in zcore_path.rglob("*.py"):
                imports = self._extract_imports(py_file)
                for imp in imports:
                    if imp.startswith("organs.D_") or "Z_Microkernel" in imp:
                        violations.append(
                            {
                                "file": str(py_file.relative_to(self.root)),
                                "rule": "No upward imports from Z-Core to organs/Z-Microkernel",
                                "violation": f"Z-Core imports {imp}",
                                "severity": "CRITICAL",
                            }
                        )

        # Check Z-Spore doesn't import organs
        zspore_path = self.layers["Z-Spore"]["path"]
        if zspore_path.exists():
            for py_file in zspore_path.rglob("*.py"):
                imports = self._extract_imports(py_file)
                for imp in imports:
                    if imp.startswith("organs.D_"):
                        violations.append(
                            {
                                "file": str(py_file.relative_to(self.root)),
                                "rule": "No upward imports from Z-Spore to organs",
                                "violation": f"Z-Spore imports {imp}",
                                "severity": "CRITICAL",
                            }
                        )

        # Check Z-Microkernel doesn't import organs
        zmicro_path = self.layers["Z-Microkernel"]["path"]
        if zmicro_path.exists():
            for py_file in zmicro_path.rglob("*.py"):
                imports = self._extract_imports(py_file)
                for imp in imports:
                    if imp.startswith("organs.D_"):
                        violations.append(
                            {
                                "file": str(py_file.relative_to(self.root)),
                                "rule": "No upward imports from Z-Microkernel to organs",
                                "violation": f"Z-Microkernel imports {imp}",
                                "severity": "CRITICAL",
                            }
                        )

        return violations

    def check_cross_domain_imports(self) -> list[dict]:
        """
        Check Rule 2: No cross-domain direct imports (must use BOS-URI)

        Organs should not directly import other organs' internal modules.
        All cross-domain communication must use BOS-URI protocol.
        """
        violations = []
        organs_path = self.layers["organs"]["path"]

        if not organs_path.exists():
            return violations

        # Get list of all domains
        domains = [d.name for d in organs_path.iterdir() if d.is_dir() and d.name.startswith("D-")]

        for domain in domains:
            domain_path = organs_path / domain
            for py_file in domain_path.rglob("*.py"):
                imports = self._extract_imports(py_file)
                for imp in imports:
                    # Check if importing from another domain
                    for other_domain in domains:
                        if other_domain == domain:
                            continue
                        if f"organs.{other_domain}" in imp:
                            violations.append(
                                {
                                    "file": str(py_file.relative_to(self.root)),
                                    "rule": "No cross-domain direct imports",
                                    "violation": f"{domain} imports {other_domain} directly instead of using BOS-URI",
                                    "severity": "HIGH",
                                    "suggestion": f"Use BOS-URI: bos://{other_domain[2:]}/resource instead",
                                }
                            )

        return violations

    def check_bos_uri_protocol_adherence(self) -> list[dict]:
        """
        Check Rule 3: BOS-URI protocol adherence

        Verify that BOS-URI patterns follow the correct format:
        bos://{ring}/{domain}/{organ}:{interface}
        """
        violations = []
        organs_path = self.layers["organs"]["path"]

        if not organs_path.exists():
            return violations

        # Pattern for BOS-URI usage
        bos_uri_pattern = re.compile(r"bos://[a-zA-Z0-9_\-/]+")

        for py_file in organs_path.rglob("*.py"):
            content = py_file.read_text()
            matches = bos_uri_pattern.findall(content)

            for uri in matches:
                # Validate BOS-URI format
                # Expected: bos://{ring}/{domain}/{organ}:{interface}
                # or bos://{domain}/{resource}
                if not self._is_valid_bos_uri(uri):
                    violations.append(
                        {
                            "file": str(py_file.relative_to(self.root)),
                            "rule": "BOS-URI protocol adherence",
                            "violation": f"Invalid BOS-URI format: {uri}",
                            "severity": "MEDIUM",
                            "suggestion": "Use format: bos://{domain}/{resource} or bos://{ring}/{domain}/{organ}:{interface}",
                        }
                    )

        return violations

    def _extract_imports(self, py_file: Path) -> list[str]:
        """Extract import statements from a Python file."""
        try:
            content = py_file.read_text()
            tree = ast.parse(content)

            imports = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.append(node.module)

            return imports
        except (SyntaxError, UnicodeDecodeError):
            return []

    def _is_valid_bos_uri(self, uri: str) -> bool:
        """Check if BOS-URI follows valid format."""
        # Allow multiple formats:
        # 1. bos://{domain}/{resource}
        # 2. bos://{domain}/ (domain prefix, will be concatenated)
        # 3. bos://{ring}/{domain}/{organ}:{interface}
        # 4. bos://node-* (dynamic node IDs)
        patterns = [
            r"^bos://[a-zA-Z0-9_\-]+/[a-zA-Z0-9_\-/:]*$",  # bos://domain/resource or bos://domain/
            r"^bos://R[0-5]/[a-z0-9_\-]+/[a-zA-Z0-9_\-]+:[a-zA-Z0-9_\-]+$",  # Full format
            r"^bos://node-[a-zA-Z0-9_\-]+$",  # Dynamic node IDs
            r"^bos://[a-zA-Z0-9_\-]+$",  # Domain-only prefix
        ]

        return any(re.match(pattern, uri) for pattern in patterns)


@pytest.fixture
def auditor(request):
    """Create auditor instance for tests."""
    root = Path(request.config.rootdir) if hasattr(request.config, "rootdir") else Path.cwd()
    # Navigate to project root
    while root != Path("/") and not (root / "nucleus").exists():
        root = root.parent
    return LayerAuthorityAudit(root)


class TestLayerAuthority:
    """Test suite for LAYER_AUTHORITY compliance."""

    def test_rule_1_no_upward_imports_from_zcore_to_organs(self, auditor):
        """Rule 1: Z-Core must not import from organs."""
        violations = auditor.check_forbidden_imports()
        zcore_violations = [v for v in violations if "Z-Core" in v.get("rule", "")]

        if zcore_violations:
            pytest.fail(
                f"Found {len(zcore_violations)} LAYER_AUTHORITY violations in Z-Core:\n"
                + "\n".join(f"  - {v['file']}: {v['violation']}" for v in zcore_violations)
            )

    def test_rule_1_no_upward_imports_from_zspore_to_organs(self, auditor):
        """Rule 1: Z-Spore must not import from organs."""
        violations = auditor.check_forbidden_imports()
        zspore_violations = [v for v in violations if "Z-Spore" in v.get("rule", "")]

        if zspore_violations:
            pytest.fail(
                f"Found {len(zspore_violations)} LAYER_AUTHORITY violations in Z-Spore:\n"
                + "\n".join(f"  - {v['file']}: {v['violation']}" for v in zspore_violations)
            )

    def test_rule_1_no_upward_imports_from_zmicrokernel_to_organs(self, auditor):
        """Rule 1: Z-Microkernel must not import from organs."""
        violations = auditor.check_forbidden_imports()
        zmicro_violations = [v for v in violations if "Z-Microkernel" in v.get("rule", "")]

        if zmicro_violations:
            pytest.fail(
                f"Found {len(zmicro_violations)} LAYER_AUTHORITY violations in Z-Microkernel:\n"
                + "\n".join(f"  - {v['file']}: {v['violation']}" for v in zmicro_violations)
            )

    def test_rule_2_no_cross_domain_direct_imports(self, auditor):
        """Rule 2: Organs must not directly import other organs."""
        violations = auditor.check_cross_domain_imports()

        if violations:
            pytest.fail(
                f"Found {len(violations)} cross-domain import violations:\n"
                + "\n".join(
                    f"  - {v['file']}: {v['violation']}\n    Suggestion: {v.get('suggestion', '')}"
                    for v in violations
                )
            )

    def test_rule_3_bos_uri_protocol_adherence(self, auditor):
        """Rule 3: BOS-URI patterns must follow correct format."""
        violations = auditor.check_bos_uri_protocol_adherence()

        if violations:
            pytest.fail(
                f"Found {len(violations)} BOS-URI protocol violations:\n"
                + "\n".join(
                    f"  - {v['file']}: {v['violation']}\n    Suggestion: {v.get('suggestion', '')}"
                    for v in violations
                )
            )

    def test_zero_violations_target(self, auditor):
        """Meta-test: All rules combined, target is zero violations."""
        all_violations = (
            auditor.check_forbidden_imports()
            + auditor.check_cross_domain_imports()
            + auditor.check_bos_uri_protocol_adherence()
        )

        if all_violations:
            # Group by severity
            critical = sum(1 for v in all_violations if v.get("severity") == "CRITICAL")
            high = sum(1 for v in all_violations if v.get("severity") == "HIGH")
            medium = sum(1 for v in all_violations if v.get("severity") == "MEDIUM")

            pytest.fail(
                f"LAYER_AUTHORITY audit failed: {len(all_violations)} total violations\n"
                f"  CRITICAL: {critical}\n"
                f"  HIGH: {high}\n"
                f"  MEDIUM: {medium}\n"
                f"Target: Zero violations"
            )
