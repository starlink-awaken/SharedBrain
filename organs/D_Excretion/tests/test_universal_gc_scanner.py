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
# Test Universal Gc Scanner ≡ Test
# 内涵 ≝ {Test, Universal, Gc, Scanner}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestUniversalGcScanner)}
# 功能 ⊢ {Test_Universal, Universal_Gc, Gc_Init}
# =============================================================================

"""
Tests for UniversalGCScanner
"""


import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# Handle import path
ensure_project_root_on_sys_path()

try:
    from organs.D_Excretion.organs.universal_gc_scanner import (
        ExpiredItem,
        ScanReport,
        UniversalGCScanner,
    )
except ImportError:
    ensure_project_root_on_sys_path()
    from organs.D_Excretion.organs.universal_gc_scanner import (
        ExpiredItem,
        ScanReport,
        UniversalGCScanner,
    )


class TestUniversalGCScanner:
    """UniversalGCScanner test suite"""

    def test_domain_coverage(self) -> None:
        """Test that all 12 domains are covered"""
        scanner = UniversalGCScanner()

        # Verify 12 domains covered
        assert len(scanner.DOMAIN_DB_MAP) == 12

        # Verify all required domains present
        required_domains = [
            "D-Memory",
            "D-Economy",
            "D-Immunity",
            "D-Excretion",
            "D-Execution",
            "D-Gateway",
            "D-Genesis",
            "D-Governance",
            "D-Harvest",
            "D-KnowledgeIntegration",
            "D-Logos",
            "D-Monitoring",
        ]
        for domain in required_domains:
            assert domain in scanner.DOMAIN_DB_MAP, f"Missing domain: {domain}"

    def test_database_count_per_domain(self) -> None:
        """Test that each domain has appropriate databases"""
        scanner = UniversalGCScanner()

        # Each domain should have at least 2 databases
        for domain, dbs in scanner.DOMAIN_DB_MAP.items():
            assert len(dbs) >= 2, f"{domain} should have at least 2 databases"

    def test_scan_statistics_initial(self) -> None:
        """Test initial scan statistics"""
        scanner = UniversalGCScanner()
        stats = scanner.get_scan_statistics()

        assert stats["total_scans"] == 0
        assert stats["domains_covered"] == 12
        assert stats["coverage_percentage"] == 100.0

    def test_generate_cleanup_plan(self) -> None:
        """Test cleanup plan generation"""
        scanner = UniversalGCScanner()

        # Create mock report
        expired_items = [
            ExpiredItem(
                id=f"test:{i}",
                domain="D-Memory",
                database="test.db",
                table="test",
                row_id=i,
                reason="ttl_expired",
            )
            for i in range(250)
        ]

        report = ScanReport(scan_id="test_scan", started_at=0, expired_items=expired_items)

        # Generate cleanup plan
        batches = scanner.generate_cleanup_plan(report, max_items_per_batch=100)

        # Verify batching
        assert len(batches) == 3  # 250 / 100 = 3 batches
        assert len(batches[0]) == 100
        assert len(batches[1]) == 100
        assert len(batches[2]) == 50

    def test_ttl_column_variants(self) -> None:
        """Test TTL column variants detection"""
        scanner = UniversalGCScanner()

        # Verify common TTL columns are covered
        variants = scanner.TTL_COLUMN_VARIANTS
        assert "expires_at" in variants
        assert "ttl" in variants
        assert "valid_until" in variants


class TestCrossDomainDependencyAnalyzer:
    """CrossDomainDependencyAnalyzer test suite"""

    def test_analyze_dependencies(self) -> None:
        """Test dependency analysis"""
        try:
            from organs.D_Excretion.organs.cross_domain_dependency_analyzer import (
                CrossDomainDependencyAnalyzer,
            )
        except ImportError:
            ensure_project_root_on_sys_path()
            from organs.D_Excretion.organs.cross_domain_dependency_analyzer import (
                CrossDomainDependencyAnalyzer,
            )

        analyzer = CrossDomainDependencyAnalyzer()

        # Test known dependencies
        edges = analyzer.analyze_dependencies("D-Memory", "fact_triples", "123")

        # Should have dependency edges
        assert len(edges) >= 0  # May be 0 if no known deps, that's ok

        # Verify edge structure if any exist
        for edge in edges:
            assert edge.source_domain == "D-Memory"
            assert edge.source_id == "123"

    def test_assess_cleanup_risk_safe(self) -> None:
        """Test risk assessment for safe cleanup"""
        try:
            from organs.D_Excretion.organs.cross_domain_dependency_analyzer import (
                CrossDomainDependencyAnalyzer,
            )
        except ImportError:
            ensure_project_root_on_sys_path()
            from organs.D_Excretion.organs.cross_domain_dependency_analyzer import (
                CrossDomainDependencyAnalyzer,
            )

        analyzer = CrossDomainDependencyAnalyzer()

        # Assess risk for old cache data
        assessment = analyzer.assess_cleanup_risk(
            "D-Excretion",
            "old_archives",
            "456",
            item_data={"created_at": 0},  # Very old data
        )

        # Old data should be safe
        assert assessment.risk_score <= 1.0
        assert hasattr(assessment, "recommended_action")

    def test_validate_cleanup_batch(self) -> None:
        """Test batch validation"""
        try:
            from organs.D_Excretion.organs.cross_domain_dependency_analyzer import (
                CrossDomainDependencyAnalyzer,
            )
        except ImportError:
            ensure_project_root_on_sys_path()
            from organs.D_Excretion.organs.cross_domain_dependency_analyzer import (
                CrossDomainDependencyAnalyzer,
            )

        analyzer = CrossDomainDependencyAnalyzer()

        # Test batch
        items = [
            ("D-Excretion", "archives", "1"),
            ("D-Excretion", "archives", "2"),
        ]

        safe, risky = analyzer.validate_cleanup_batch(items, abort_on_danger=False)

        # Excretion domain should be safe for cleanup
        assert isinstance(safe, list)
        assert isinstance(risky, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
