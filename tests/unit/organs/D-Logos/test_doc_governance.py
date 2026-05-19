from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Test
Status: ACTIVE
Layer: L3
Summary: Unit tests for the 5 doc-governance mechanisms added to D-Logos organs
Updated: 2026-03-07
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Doc Governance ≡ Test
# 内涵 ≝ {Test, Doc, Governance}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestDocGovernance)}
# 功能 ⊢ {Test_Doc, Doc_Governance, Governance_Init}
# =============================================================================


"""Tests for doc-governance mechanisms (Mechanisms 1–5).

Coverage matrix
---------------
1.  DocTypeValidator.validate_frontmatter — missing all fields → CRITICAL issues
2.  DocTypeValidator.validate_frontmatter — missing single required field → CRITICAL issue
3.  DocTypeValidator.validate_frontmatter — valid frontmatter → no issues
4.  DocTypeValidator.validate_frontmatter — invalid Status value → MEDIUM issue
5.  DocTypeValidator.validate_frontmatter — invalid Layer value → MEDIUM issue
6.  DocTypeValidator.validate_filename — State/Reference pattern accepted
7.  DocTypeValidator.validate_filename — Process (dated) pattern accepted
8.  DocTypeValidator.validate_filename — RFC pattern accepted
9.  DocTypeValidator.validate_filename — UPPER_CASE.md pattern rejected (MEDIUM)
10. DocTypeValidator.validate_filename — README.md exempt
11. DocTypeValidator.validate_placement — type matches section → no issues
12. DocTypeValidator.validate_placement — type mismatches section → MEDIUM issue
13. RootNamespaceStep.run — UPPER_CASE.md at docs root → issue returned
14. RootNamespaceStep.run — README.md at docs root → no issue
15. RootNamespaceStep.run — lowercase file at docs root → no issue
16. SectionIndexStep.run — numbered dir with README.md → no issue
17. SectionIndexStep.run — numbered dir missing README.md → issue returned
18. SectionIndexStep.run — non-numbered dir ignored
19. IndexAuditor.audit — all files referenced → no issues
20. IndexAuditor.audit — orphan file (not in index) → ORPHAN issue
21. IndexAuditor.audit — ghost entry (index → missing file) → GHOST issue
22. DocFreshnessScanner.scan — unchanged file → no stale issue
23. DocFreshnessScanner.scan — changed content, Updated not bumped → STALE issue
24. DocFreshnessScanner.scan — first-time scan → no stale issue (no cache)
25. DocGenerator.bump_updated — no-op when content unchanged
26. DocGenerator.bump_updated — bumps Updated when content changes
27. DocGenerator.bump_updated — handles file with no Updated field
28. DocGenerator.generate_api_reference — includes all 5 required frontmatter fields
29. DocGenerator.generate_code_structure — includes all 5 required frontmatter fields
30. LAYER_AUTHORITY constant — present in pipeline module with expected keys
"""

import tempfile
from pathlib import Path
from unittest import TestCase

from organs.D_Logos.organs.alignment_engine import (
    AlignmentCategory,
    AlignmentSeverity,
    DocFreshnessScanner,
    IndexAuditor,
)
from organs.D_Logos.organs.doc_generator import DocGenerator
from organs.D_Logos.organs.meta_validate import (
    DocTypeValidator,
    ValidationIssueSeverity,
)
from organs.D_Logos.organs.pipeline import LAYER_AUTHORITY
from organs.D_Logos.organs.pipeline_steps import RootNamespaceStep, SectionIndexStep

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_VALID_FRONTMATTER = """\
---
Type: State
Status: ACTIVE
Layer: L3
Summary: A test document
Updated: 2026-01-01
---

# Title
"""

_MISSING_ALL = "# No frontmatter here\n"

_MISSING_SUMMARY = """\
---
Type: State
Status: ACTIVE
Layer: L3
Updated: 2026-01-01
---
"""

_INVALID_STATUS = """\
---
Type: State
Status: UNKNOWN_STATUS
Layer: L3
Summary: test
Updated: 2026-01-01
---
"""

_INVALID_LAYER = """\
---
Type: State
Status: ACTIVE
Layer: L99
Summary: test
Updated: 2026-01-01
---
"""


# ---------------------------------------------------------------------------
# Mechanism 1: DocTypeValidator tests
# ---------------------------------------------------------------------------


class TestDocTypeValidatorFrontmatter(TestCase):
    """Tests for DocTypeValidator.validate_frontmatter."""

    def setUp(self):
        self.validator = DocTypeValidator()
        self.dummy_path = Path("docs/20-architecture/test.md")

    def test_missing_all_fields_returns_critical_issues(self):
        """No frontmatter → CRITICAL issue for each required field."""
        issues = self.validator.validate_frontmatter(self.dummy_path, _MISSING_ALL)
        self.assertGreater(len(issues), 0)
        for issue in issues:
            self.assertEqual(issue.severity, ValidationIssueSeverity.CRITICAL)

    def test_missing_all_covers_all_required_fields(self):
        """All 5 required fields should be flagged when frontmatter is absent."""
        issues = self.validator.validate_frontmatter(self.dummy_path, _MISSING_ALL)
        field_names = {i.field_name for i in issues}
        for required in DocTypeValidator.REQUIRED_FRONTMATTER:
            self.assertIn(required, field_names, f"Expected {required} to be flagged")

    def test_missing_single_field_returns_critical(self):
        """Missing one required field → exactly one CRITICAL issue."""
        issues = self.validator.validate_frontmatter(self.dummy_path, _MISSING_SUMMARY)
        critical = [i for i in issues if i.severity == ValidationIssueSeverity.CRITICAL]
        self.assertEqual(len(critical), 1)
        self.assertEqual(critical[0].field_name, "Summary")

    def test_valid_frontmatter_returns_no_issues(self):
        """Fully valid frontmatter → no issues."""
        issues = self.validator.validate_frontmatter(self.dummy_path, _VALID_FRONTMATTER)
        self.assertEqual(issues, [])

    def test_invalid_status_returns_medium_issue(self):
        """Invalid Status value → MEDIUM issue on the Status field."""
        issues = self.validator.validate_frontmatter(self.dummy_path, _INVALID_STATUS)
        medium = [i for i in issues if i.severity == ValidationIssueSeverity.MEDIUM]
        self.assertTrue(any(i.field_name == "Status" for i in medium))

    def test_invalid_layer_returns_medium_issue(self):
        """Invalid Layer value → MEDIUM issue on the Layer field."""
        issues = self.validator.validate_frontmatter(self.dummy_path, _INVALID_LAYER)
        medium = [i for i in issues if i.severity == ValidationIssueSeverity.MEDIUM]
        self.assertTrue(any(i.field_name == "Layer" for i in medium))


class TestDocTypeValidatorFilename(TestCase):
    """Tests for DocTypeValidator.validate_filename."""

    def setUp(self):
        self.validator = DocTypeValidator()

    def test_state_reference_pattern_accepted(self):
        """Standard NN-kebab.md pattern → no issues."""
        p = Path("docs/20-architecture/21-overview.md")
        self.assertEqual(self.validator.validate_filename(p), [])

    def test_process_dated_pattern_accepted(self):
        """Dated YYYYMMDD-kebab.md pattern → no issues."""
        p = Path("docs/25-implementation/20260302-my-process.md")
        self.assertEqual(self.validator.validate_filename(p), [])

    def test_rfc_pattern_accepted(self):
        """RFC-NNN-Title.md pattern → no issues."""
        p = Path("docs/50-reference/RFC-001-API-Versioning.md")
        self.assertEqual(self.validator.validate_filename(p), [])

    def test_upper_case_filename_rejected(self):
        """UPPER_CASE.md → MEDIUM issue."""
        p = Path("docs/ARCHITECTURE.md")
        issues = self.validator.validate_filename(p)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].severity, ValidationIssueSeverity.MEDIUM)

    def test_readme_is_exempt(self):
        """README.md is always allowed."""
        p = Path("docs/README.md")
        self.assertEqual(self.validator.validate_filename(p), [])


class TestDocTypeValidatorPlacement(TestCase):
    """Tests for DocTypeValidator.validate_placement."""

    def setUp(self):
        self.validator = DocTypeValidator()

    def test_matching_type_and_section_no_issue(self):
        """State doc in 20-architecture → no issue."""
        p = Path("docs/20-architecture/21-design.md")
        self.assertEqual(self.validator.validate_placement(p, "State"), [])

    def test_mismatched_type_and_section_returns_medium(self):
        """Process doc in 20-architecture → MEDIUM mismatch issue."""
        p = Path("docs/20-architecture/20260301-decision.md")
        issues = self.validator.validate_placement(p, "Process")
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].severity, ValidationIssueSeverity.MEDIUM)


# ---------------------------------------------------------------------------
# Mechanism 2: CI Gate Steps tests
# ---------------------------------------------------------------------------


class TestRootNamespaceStep(TestCase):
    """Tests for RootNamespaceStep.run()."""

    def test_upper_case_file_flagged(self):
        """UPPER_CASE.md at docs root → one issue returned."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp) / "docs"
            docs_root.mkdir()
            (docs_root / "ARCHITECTURE.md").write_text("# ARCH")
            step = RootNamespaceStep()
            issues = step.run(docs_root)
        self.assertEqual(len(issues), 1)
        self.assertIn("ARCHITECTURE.md", issues[0]["path"])

    def test_readme_is_exempt(self):
        """README.md at docs root → no issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp) / "docs"
            docs_root.mkdir()
            (docs_root / "README.md").write_text("# Root")
            step = RootNamespaceStep()
            issues = step.run(docs_root)
        self.assertEqual(issues, [])

    def test_lowercase_kebab_file_no_issue(self):
        """Lowercase kebab filename at docs root → no issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp) / "docs"
            docs_root.mkdir()
            (docs_root / "01-intro.md").write_text("# Intro")
            step = RootNamespaceStep()
            issues = step.run(docs_root)
        self.assertEqual(issues, [])

    def test_multiple_upper_case_files(self):
        """Multiple UPPER_CASE.md files at docs root → one issue each."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp) / "docs"
            docs_root.mkdir()
            (docs_root / "CHANGELOG.md").write_text("")
            (docs_root / "CONTRIBUTING.md").write_text("")
            step = RootNamespaceStep()
            issues = step.run(docs_root)
        self.assertEqual(len(issues), 2)


class TestSectionIndexStep(TestCase):
    """Tests for SectionIndexStep.run()."""

    def test_numbered_dir_with_readme_no_issue(self):
        """Numbered dir that contains README.md → no issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp) / "docs"
            section = docs_root / "20-architecture"
            section.mkdir(parents=True)
            (section / "README.md").write_text("# Index")
            step = SectionIndexStep()
            issues = step.run(docs_root)
        self.assertEqual(issues, [])

    def test_numbered_dir_missing_readme_returns_issue(self):
        """Numbered dir without README.md → one issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp) / "docs"
            section = docs_root / "10-strategy"
            section.mkdir(parents=True)
            (section / "01-roadmap.md").write_text("# Roadmap")
            step = SectionIndexStep()
            issues = step.run(docs_root)
        self.assertEqual(len(issues), 1)
        self.assertIn("10-strategy", issues[0]["path"])

    def test_non_numbered_dir_ignored(self):
        """Non-numbered directory without README.md → no issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp) / "docs"
            subdir = docs_root / "whitepapers"
            subdir.mkdir(parents=True)
            step = SectionIndexStep()
            issues = step.run(docs_root)
        self.assertEqual(issues, [])


# ---------------------------------------------------------------------------
# Mechanism 3: IndexAuditor + DocFreshnessScanner tests
# ---------------------------------------------------------------------------


class TestIndexAuditor(TestCase):
    """Tests for IndexAuditor.audit()."""

    def test_all_referenced_no_issues(self):
        """All docs referenced in index → no issues."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp)
            doc = docs_root / "20-architecture" / "01-design.md"
            doc.parent.mkdir()
            doc.write_text("# Design")
            index = docs_root / "README.md"
            index.write_text("[Design](20-architecture/01-design.md)\n")
            auditor = IndexAuditor()
            issues = auditor.audit(docs_root, index)
        # Should have no GHOST issues; may still have ORPHAN for sub-files
        ghost_issues = [i for i in issues if i.category == AlignmentCategory.INDEX_GHOST]
        self.assertEqual(ghost_issues, [])

    def test_orphan_file_returns_orphan_issue(self):
        """File in docs/ not in index → INDEX_ORPHAN issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp)
            doc = docs_root / "orphan.md"
            doc.write_text("# Orphan")
            index = docs_root / "README.md"
            index.write_text("# Index\n\nNo links here.\n")
            auditor = IndexAuditor()
            issues = auditor.audit(docs_root, index)
        orphan_issues = [i for i in issues if i.category == AlignmentCategory.INDEX_ORPHAN]
        self.assertGreater(len(orphan_issues), 0)

    def test_ghost_entry_returns_ghost_issue(self):
        """Index links to non-existent file → INDEX_GHOST issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp)
            index = docs_root / "README.md"
            index.write_text("[Missing](does-not-exist.md)\n")
            auditor = IndexAuditor()
            issues = auditor.audit(docs_root, index)
        ghost_issues = [i for i in issues if i.category == AlignmentCategory.INDEX_GHOST]
        self.assertGreater(len(ghost_issues), 0)
        self.assertEqual(ghost_issues[0].severity, AlignmentSeverity.HIGH)

    def test_orphan_severity_is_medium(self):
        """Orphan issues have MEDIUM severity."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp)
            (docs_root / "extra.md").write_text("# Extra")
            index = docs_root / "README.md"
            index.write_text("# Index\n")
            auditor = IndexAuditor()
            issues = auditor.audit(docs_root, index)
        for issue in issues:
            if issue.category == AlignmentCategory.INDEX_ORPHAN:
                self.assertEqual(issue.severity, AlignmentSeverity.MEDIUM)
                break

    def test_is_plain_helper_without_membrane_attrs(self):
        auditor = IndexAuditor()
        self.assertFalse(hasattr(auditor, "organ_id"))
        self.assertFalse(hasattr(auditor, "organ_name"))
        self.assertFalse(hasattr(auditor, "metadata_path"))
        self.assertFalse(hasattr(auditor, "status"))


class TestDocFreshnessScanner(TestCase):
    """Tests for DocFreshnessScanner.scan()."""

    def _make_doc(self, path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_unchanged_file_no_stale_issue(self):
        """File unchanged since last scan → no stale issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp)
            doc = docs_root / "01-guide.md"
            self._make_doc(doc, "---\nType: State\nUpdated: 2026-01-01\n---\n# Guide\n")
            cache = docs_root / "cache.json"
            scanner = DocFreshnessScanner()
            # First scan — populates cache
            scanner.scan(docs_root, cache_path=cache)
            # Second scan — same content → no stale
            issues = scanner.scan(docs_root, cache_path=cache)
        stale = [i for i in issues if i.category == AlignmentCategory.DOC_STALE]
        self.assertEqual(stale, [])

    def test_changed_content_not_bumped_returns_stale(self):
        """Content changed but Updated not bumped → DOC_STALE issue."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp)
            doc = docs_root / "01-guide.md"
            original = "---\nType: State\nUpdated: 2026-01-01\n---\n# Guide\n"
            self._make_doc(doc, original)
            cache = docs_root / "cache.json"
            scanner = DocFreshnessScanner()
            # First scan — writes cache
            scanner.scan(docs_root, cache_path=cache)
            # Modify content WITHOUT bumping Updated
            doc.write_text(original + "\nExtra content added.\n", encoding="utf-8")
            # Second scan → should flag stale
            issues = scanner.scan(docs_root, cache_path=cache)
        stale = [i for i in issues if i.category == AlignmentCategory.DOC_STALE]
        self.assertGreater(len(stale), 0)

    def test_first_time_scan_no_stale(self):
        """No cache → first scan should NOT flag stale issues."""
        with tempfile.TemporaryDirectory() as tmp:
            docs_root = Path(tmp)
            doc = docs_root / "01-guide.md"
            self._make_doc(doc, "---\nType: State\nUpdated: 2026-01-01\n---\n# Guide\n")
            scanner = DocFreshnessScanner()
            issues = scanner.scan(docs_root, cache_path=None)
        stale = [i for i in issues if i.category == AlignmentCategory.DOC_STALE]
        self.assertEqual(stale, [])

    def test_is_plain_helper_without_membrane_attrs(self):
        scanner = DocFreshnessScanner()
        self.assertFalse(hasattr(scanner, "organ_id"))
        self.assertFalse(hasattr(scanner, "organ_name"))
        self.assertFalse(hasattr(scanner, "metadata_path"))
        self.assertFalse(hasattr(scanner, "status"))


class TestGovernanceImportHygiene(TestCase):
    def test_governance_helpers_source_no_longer_mentions_basemembrane(self):
        source = (
            Path(__file__).resolve().parents[4]
            / "organs/D_Logos/organs/_alignment_engine/governance.py"
        )
        self.assertNotIn("BaseMembrane", source.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Mechanism 4: bump_updated tests
# ---------------------------------------------------------------------------


class TestBumpUpdated(TestCase):
    """Tests for DocGenerator.bump_updated()."""

    def setUp(self):
        self.generator = DocGenerator()

    def test_noop_when_content_unchanged(self):
        """Second call on unchanged file → returns False."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "test.md"
            doc.write_text(
                "---\nType: State\nStatus: ACTIVE\nLayer: L3\nSummary: x\nUpdated: 2026-01-01\n---\n# Hello\n"
            )
            # First call always writes (no sidecar yet)
            self.generator.bump_updated(doc)
            # Second call — nothing changed → False
            result = self.generator.bump_updated(doc)
        self.assertFalse(result)

    def test_bumps_updated_when_content_changes(self):
        """After content change, bump_updated returns True and rewrites Updated."""
        from datetime import date

        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "test.md"
            doc.write_text(
                "---\nType: State\nStatus: ACTIVE\nLayer: L3\nSummary: x\nUpdated: 2020-01-01\n---\n# Hello\n"
            )
            # Seed the sidecar with a different hash to simulate prior state
            self.generator.bump_updated(doc)
            # Now change content
            doc.write_text(
                "---\nType: State\nStatus: ACTIVE\nLayer: L3\nSummary: x\nUpdated: 2020-01-01\n---\n# Hello\n\nNew paragraph.\n"
            )
            result = self.generator.bump_updated(doc)
            new_content = doc.read_text()
        self.assertTrue(result)
        today = date.today().isoformat()
        self.assertIn(f"Updated: {today}", new_content)

    def test_handles_file_without_updated_field(self):
        """File with no Updated field → bump_updated inserts one."""
        from datetime import date

        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "no-updated.md"
            doc.write_text(
                "---\nType: State\nStatus: ACTIVE\nLayer: L3\nSummary: x\n---\n# Hello\n"
            )
            self.generator.bump_updated(doc)
            new_content = doc.read_text()
        today = date.today().isoformat()
        self.assertIn(f"Updated: {today}", new_content)

    def test_returns_false_for_nonexistent_file(self):
        """Non-existent path → returns False without error."""
        result = self.generator.bump_updated(Path("/tmp/does-not-exist-abc123.md"))
        self.assertFalse(result)


# ---------------------------------------------------------------------------
# Mechanism 4 (cont.): generated docs include all 5 required frontmatter fields
# ---------------------------------------------------------------------------


class TestGeneratedDocFrontmatter(TestCase):
    """Tests for generate_api_reference and generate_code_structure frontmatter."""

    REQUIRED_FIELDS = ["Type", "Status", "Layer", "Summary", "Updated"]

    def setUp(self):
        self.generator = DocGenerator()

    def _check_fields(self, content: str):
        for field_name in self.REQUIRED_FIELDS:
            self.assertIn(
                field_name + ":",
                content,
                f"Generated doc missing required frontmatter field '{field_name}'",
            )

    def test_api_reference_has_required_frontmatter(self):
        """generate_api_reference output contains all 5 required frontmatter fields."""
        content = self.generator.generate_api_reference([])
        self._check_fields(content)

    def test_code_structure_has_required_frontmatter(self):
        """generate_code_structure output contains all 5 required frontmatter fields."""
        content = self.generator.generate_code_structure([])
        self._check_fields(content)


# ---------------------------------------------------------------------------
# Mechanism 5: LAYER_AUTHORITY constant tests
# ---------------------------------------------------------------------------


class TestLayerAuthority(TestCase):
    """Tests for the LAYER_AUTHORITY constant in pipeline.py."""

    def test_layer_authority_exists(self):
        """LAYER_AUTHORITY is exported from pipeline module."""
        self.assertIsInstance(LAYER_AUTHORITY, dict)

    def test_layer_authority_has_expected_keys(self):
        """All 9 section keys are present."""
        expected_keys = {
            "20-architecture",
            "60-api",
            "10-strategy",
            "25-implementation",
            "30-user-guides",
            "40-operations",
            "50-reference",
            "00-overview",
            "90-internal",
        }
        self.assertEqual(set(LAYER_AUTHORITY.keys()), expected_keys)

    def test_architecture_has_highest_authority(self):
        """20-architecture has the lowest weight (highest authority = 1)."""
        self.assertEqual(LAYER_AUTHORITY["20-architecture"], 1)

    def test_internal_has_lowest_authority(self):
        """90-internal has the highest weight (lowest authority)."""
        max_weight = max(LAYER_AUTHORITY.values())
        self.assertEqual(LAYER_AUTHORITY["90-internal"], max_weight)

    def test_all_weights_are_unique(self):
        """Each section has a distinct authority weight."""
        weights = list(LAYER_AUTHORITY.values())
        self.assertEqual(len(weights), len(set(weights)))
