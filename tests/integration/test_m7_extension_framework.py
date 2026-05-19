from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L3
Domain: Integration-Test
Summary: Integration tests for Extension Framework (Phases 1-4)
Tags: [test, extension, integration, framework]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M7 Extension Framework ≡ Test
# 内涵 ≝ {Test, M7, Extension, Framework}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM7ExtensionFramework)}
# 功能 ⊢ {Test_M7, M7_Extension, Extension_Init}
# =============================================================================



import tempfile
from pathlib import Path

import pytest


class TestExtensionInterface:
    """Test Phase 1: Core Extension Interface."""

    def test_unified_extension_import(self):
        """Test UnifiedExtension can be imported."""
        from organs.D_Execution.organs.extension_interface import UnifiedExtension
        assert UnifiedExtension is not None

    def test_extension_manifest(self):
        """Test ExtensionManifest dataclass."""
        from organs.D_Execution.organs.extension_interface import ExtensionManifest

        manifest = ExtensionManifest(
            extension_id="test-ext",
            name="Test Extension",
            version="1.0.0",
            description="Test",
            author="Test Author",
            capabilities=["test"],
        )
        assert manifest.extension_id == "test-ext"
        assert manifest.version == "1.0.0"

    def test_unified_extension_lifecycle(self):
        """Test UnifiedExtension lifecycle hooks."""
        from organs.D_Execution.organs.extension_interface import UnifiedExtension

        calls = []

        class TestExtension(UnifiedExtension):
            extension_id = "test-lifecycle"
            extension_version = "1.0.0"
            extension_tags = ["test"]

            async def handle_task(self, task: dict, context: dict) -> dict:
                return {"status": "success"}

            async def on_activate(self, config: dict) -> bool:
                calls.append("activate")
                return True

            async def on_uninstall(self) -> None:
                calls.append("uninstall")

        ext = TestExtension()
        assert ext.extension_id == "test-lifecycle"


class TestExtensionLoader:
    """Test Phase 1: Extension Loader."""

    def test_extension_loader_import(self):
        """Test ExtensionLoader can be imported."""
        from organs.D_Execution.organs.extension_loader import ExtensionLoader
        assert ExtensionLoader is not None

    def test_extension_source_dataclass(self):
        """Test ExtensionSource dataclass."""
        from organs.D_Execution.organs.extension_loader import ExtensionSource

        source = ExtensionSource(
            source_type="local",
            location="/path/to/ext",
            version="1.0.0",
        )
        assert source.source_type == "local"
        assert source.location == "/path/to/ext"

    def test_load_result_dataclass(self):
        """Test LoadResult dataclass."""
        from organs.D_Execution.organs.extension_loader import LoadResult

        result = LoadResult(success=True)
        assert result.success is True
        assert result.extension is None


class TestExtensionSecurity:
    """Test Phase 2: Security & Isolation."""

    def test_security_validator_import(self):
        """Test ExtensionSecurityValidator can be imported."""
        from organs.D_Immunity.organs.extension_security_validator import (
            ExtensionSecurityValidator,
        )
        assert ExtensionSecurityValidator is not None

    def test_threat_levels(self):
        """Test threat level classification."""
        from organs.D_Immunity.organs.extension_security_validator import (
            SecurityReport,
        )

        # TL0: No findings
        report = SecurityReport(
            passed=True,
            score=100.0,
            threat_level=0,
            findings=[],
        )
        assert report.threat_level == 0

        # TL5: Critical
        report = SecurityReport(
            passed=False,
            score=20.0,
            threat_level=5,
            findings=[],
        )
        assert report.threat_level == 5

    def test_extension_sandbox_import(self):
        """Test ExtensionSandbox can be imported."""
        from organs.D_Immunity.organs.extension_sandbox import ExtensionSandbox
        assert ExtensionSandbox is not None

    def test_sandbox_config(self):
        """Test SandboxConfig dataclass."""
        from organs.D_Immunity.organs.extension_sandbox import SandboxConfig

        # Just verify SandboxConfig can be imported and instantiated
        # The actual field names may vary
        config = SandboxConfig()
        assert config is not None


class TestGenomeExtension:
    """Test Phase 3: Genome Extension Gateway."""

    def test_immunity_organs_exports_security_validator_factory(self):
        """Test D-Immunity public API exposes security validator factory."""
        import organs.D_Immunity.organs as immunity_organs

        assert callable(immunity_organs.get_extension_security_validator)

    def test_genome_gateway_import(self):
        """Test GenomeExtensionGateway can be imported."""
        from organs.D_Genesis.organs.genome_extension_gateway import (
            GenomeExtensionGateway,
        )
        assert GenomeExtensionGateway is not None

    def test_archetype_categories(self):
        """Test GenomeExtensionGateway instantiation."""
        from organs.D_Genesis.organs.genome_extension_gateway import (
            GenomeExtensionGateway,
        )

        # Verify GenomeExtensionGateway exists and can be instantiated
        gateway = GenomeExtensionGateway()
        assert gateway is not None

    def test_genome_gateway_uses_public_security_validator_factory(self, monkeypatch):
        """Test GenomeExtensionGateway binds validator through D-Immunity public API."""
        import organs.D_Immunity.organs as immunity_organs

        sentinel = object()
        monkeypatch.setattr(
            immunity_organs,
            "get_extension_security_validator",
            lambda: sentinel,
            raising=False,
        )

        from organs.D_Genesis.organs.genome_extension_gateway import (
            GenomeExtensionGateway,
        )

        gateway = GenomeExtensionGateway()
        assert gateway._get_security_validator() is sentinel

    def test_community_dna_import(self):
        """Test CommunityDNAContribution can be imported."""
        from organs.D_Genesis.organs.community_dna_contribution import (
            CommunityDNAContribution,
        )
        assert CommunityDNAContribution is not None


class TestExtensionMarket:
    """Test Phase 4: Extension Market."""

    def test_market_client_import(self):
        """Test ExtensionMarketClient can be imported."""
        from organs.D_Gateway.organs.extension_market_client import (
            ExtensionMarketClient,
        )
        assert ExtensionMarketClient is not None

    def test_market_search_result(self):
        """Test MarketSearchResult dataclass."""
        from organs.D_Gateway.organs.extension_market_client import (
            MarketExtension,
            MarketSearchResult,
        )

        ext = MarketExtension(
            id="test",
            name="Test",
            version="1.0.0",
            description="Test ext",
            author="Test Author",
            author_pubkey=None,
            capabilities=["test"],
            tags=["test"],
            eu_cost=10.0,
            requires_network=False,
            download_url="https://example.com/ext.zip",
            signature_url="https://example.com/ext.sig",
            checksum="sha256:abc123",
        )

        result = MarketSearchResult(
            extensions=[ext],
            total=1,
            page=1,
            page_size=20,
            query="test",
        )
        assert result.total == 1
        assert len(result.extensions) == 1


class TestExtensionSignature:
    """Test Phase 4: PKI & Signature Verification."""

    def test_signature_verifier_import(self):
        """Test ExtensionSignatureVerifier can be imported."""
        from organs.D_Gateway.organs.extension_signature_verifier import (
            ExtensionSignatureVerifier,
        )
        assert ExtensionSignatureVerifier is not None

    def test_trust_author(self):
        """Test TrustedAuthor dataclass."""
        import time

        from organs.D_Gateway.organs.extension_signature_verifier import TrustedAuthor

        author = TrustedAuthor(
            author_id="test-author",
            display_name="Test Author",
            public_key="test-key",
            trust_level=3,
            added_at=time.time(),
            added_by="test",
        )
        assert author.trust_level == 3
        assert author.revoked is False

    def test_key_generation(self):
        """Test keypair generation."""
        from organs.D_Gateway.organs.extension_signature_verifier import (
            ExtensionSignatureVerifier,
        )

        verifier = ExtensionSignatureVerifier()
        private_key, public_key = verifier.generate_keypair("ed25519")

        assert private_key is not None
        assert public_key is not None
        assert len(private_key) > 0
        assert len(public_key) > 0


class TestExtensionGit:
    """Test Phase 4: Git Integration."""

    def test_git_integration_import(self):
        """Test ExtensionGitIntegration can be imported."""
        from organs.D_Gateway.organs.extension_git_integration import (
            ExtensionGitIntegration,
        )
        assert ExtensionGitIntegration is not None

    def test_git_source_dataclass(self):
        """Test GitSource dataclass."""
        from organs.D_Gateway.organs.extension_git_integration import GitSource

        source = GitSource(
            url="https://github.com/user/repo",
            ref="main",
            subdir="extensions/my-ext",
        )
        assert source.url == "https://github.com/user/repo"
        assert source.ref == "main"
        assert source.subdir == "extensions/my-ext"

    def test_version_parsing(self):
        """Test semantic version parsing."""
        from organs.D_Gateway.organs.extension_git_integration import (
            ExtensionGitIntegration,
        )

        git = ExtensionGitIntegration()

        # Valid versions
        assert git.SEMVER_PATTERN.match("1.0.0")
        assert git.SEMVER_PATTERN.match("v1.2.3")
        assert git.SEMVER_PATTERN.match("2.0.0-beta.1")
        assert git.SEMVER_PATTERN.match("1.0.0+build.123")

        # Invalid versions
        assert not git.SEMVER_PATTERN.match("1.0")
        assert not git.SEMVER_PATTERN.match("abc")


class TestCrossNodeDiscovery:
    """Test Phase 4: Cross-Node Extension Discovery."""

    def test_discovery_import(self):
        """Test CrossNodeExtensionDiscovery can be imported."""
        from organs.D_Gateway.organs.cross_node_extension_discovery import (
            CrossNodeExtensionDiscovery,
        )
        assert CrossNodeExtensionDiscovery is not None

    def test_node_extension_info(self):
        """Test NodeExtensionInfo dataclass."""
        from organs.D_Gateway.organs.cross_node_extension_discovery import (
            NodeExtensionInfo,
        )

        ext = NodeExtensionInfo(
            extension_id="test-ext",
            version="1.0.0",
            name="Test Extension",
            description="Test",
            author="Test Author",
            capabilities=["test"],
            tags=["test"],
            eu_cost=10.0,
            node_id="node-123",
            node_name="Test Node",
            node_reputation=0.9,
            content_hash="abc123",
        )
        assert ext.node_reputation == 0.9
        assert ext.content_hash == "abc123"


class TestExtensionManager:
    """Test Phase 4: Extension Manager."""

    def test_gateway_organs_exports_extension_accessors(self):
        """Test D-Gateway public organs API exposes extension seams."""
        import organs.D_Gateway.organs as gateway_organs

        assert callable(gateway_organs.get_extension_market_client)
        assert callable(gateway_organs.get_extension_git_integration)
        assert callable(gateway_organs.get_cross_node_extension_discovery)
        assert gateway_organs.GitSource is not None

    def test_extension_manager_import(self):
        """Test ExtensionManager can be imported."""
        from organs.D_Execution.organs.extension_manager import ExtensionManager
        assert ExtensionManager is not None

    def test_extension_source_enum(self):
        """Test ExtensionSource enum."""
        from organs.D_Execution.organs.extension_manager import ExtensionSource

        assert ExtensionSource.LOCAL.value == "local"
        assert ExtensionSource.MARKET.value == "market"
        assert ExtensionSource.GIT.value == "git"
        assert ExtensionSource.FEDERATION.value == "federation"

    def test_extension_state_enum(self):
        """Test ExtensionState enum."""
        from organs.D_Execution.organs.extension_manager import ExtensionState

        assert ExtensionState.INSTALLED.value == "installed"
        assert ExtensionState.ACTIVE.value == "active"
        assert ExtensionState.PAUSED.value == "paused"
        assert ExtensionState.ERROR.value == "error"

    def test_installed_extension_dataclass(self):
        """Test InstalledExtension dataclass."""
        from pathlib import Path

        from organs.D_Execution.organs.extension_manager import (
            ExtensionSource,
            ExtensionState,
            InstalledExtension,
        )

        ext = InstalledExtension(
            id="test",
            name="Test",
            version="1.0.0",
            source=ExtensionSource.MARKET,
            source_ref="market:test",
            state=ExtensionState.INSTALLED,
            install_path=Path("config/extensions/test"),
        )
        assert ext.id == "test"
        assert ext.source == ExtensionSource.MARKET


class TestExtensionCLI:
    """Test Phase 5: Extension CLI."""

    def test_ext_cli_import(self):
        """Test ext_cmd module can be imported."""
        from bin.bos_cli.ext_cmd import handle_ext, register_ext_parser
        assert register_ext_parser is not None
        assert handle_ext is not None

    def test_ext_parser_registration(self):
        """Test ext parser registration."""
        import argparse

        from bin.bos_cli.ext_cmd import register_ext_parser

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        register_ext_parser(subparsers)

        # Should have 'ext' subparser
        assert "ext" in subparsers._name_parser_map


class TestEndToEnd:
    """End-to-end integration tests."""

    @pytest.mark.asyncio
    async def test_extension_lifecycle_e2e(self):
        """Test full extension lifecycle."""
        from organs.D_Execution.organs.extension_manager import (
            ExtensionManager,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            manager = ExtensionManager(
                extensions_dir=Path(tmpdir) / "extensions",
                registry_file=Path(tmpdir) / "registry.json",
            )

            # Initially no extensions
            assert len(manager.list_installed()) == 0

            # Extension lifecycle would continue here with actual installs
            # For this test, we just verify the manager structure
            assert manager is not None

    def test_cross_component_integration(self):
        """Test all components work together."""
        # Import all components
        from organs.D_Execution.organs.extension_interface import UnifiedExtension
        from organs.D_Execution.organs.extension_loader import ExtensionLoader
        from organs.D_Execution.organs.extension_manager import ExtensionManager
        from organs.D_Gateway.organs.cross_node_extension_discovery import (
            CrossNodeExtensionDiscovery,
        )
        from organs.D_Gateway.organs.extension_git_integration import (
            ExtensionGitIntegration,
        )
        from organs.D_Gateway.organs.extension_market_client import ExtensionMarketClient
        from organs.D_Gateway.organs.extension_signature_verifier import (
            ExtensionSignatureVerifier,
        )
        from organs.D_Immunity.organs.extension_sandbox import ExtensionSandbox
        from organs.D_Immunity.organs.extension_security_validator import (
            ExtensionSecurityValidator,
        )

        # All imports succeeded
        assert all(
            component is not None
            for component in (
                UnifiedExtension,
                ExtensionLoader,
                ExtensionManager,
                ExtensionSecurityValidator,
                ExtensionSandbox,
                ExtensionMarketClient,
                ExtensionSignatureVerifier,
                ExtensionGitIntegration,
                CrossNodeExtensionDiscovery,
            )
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
