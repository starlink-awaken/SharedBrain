"""
Unit tests for metadata_fixer.py

Authority: 04-governance/02-standards/testing-standard.md
"""
import pytest
from pathlib import Path
from metadata_fixer import (
    infer_owner,
    infer_authority,
    REQUIRED_KEYS,
    DEFAULTS,
    AUTHORITY_MAP,
)


class TestInferOwner:
    """Test owner inference logic."""
    
    def test_infer_owner_worker_pattern(self):
        """Test inference for worker files."""
        assert infer_owner("05-actors/03-workers/@worker-claude.md") == "@Claude"
        assert infer_owner("05-actors/03-workers/@worker-glm.md") == "@Glm"
    
    def test_infer_owner_actors_directory(self):
        """Test inference for actors directory."""
        assert infer_owner("05-actors/02-executives/cto.md") == "@Board"
        assert infer_owner("05-actors/01-board/bridge.md") == "@Board"
    
    def test_infer_owner_heaven_layer(self):
        """Test inference for heaven layer."""
        assert infer_owner("02-heaven/01-being/prime-axiom.md") == "@Prime"
        assert infer_owner("02-heaven/03-constraint/meta-rules.md") == "@Prime"
    
    def test_infer_owner_philosophy_layer(self):
        """Test inference for philosophy layer."""
        assert infer_owner("01-philosophy/02-dimensions/hierarchy.md") == "@Prime"
    
    def test_infer_owner_default(self):
        """Test default owner inference."""
        assert infer_owner("06-context/README.md") == "@Avatar"
        assert infer_owner("10-support/scripts/test.py") == "@Avatar"


class TestInferAuthority:
    """Test authority inference logic."""
    
    def test_infer_authority_philosophy(self):
        """Test authority inference for philosophy layer."""
        result = infer_authority("01-philosophy/02-dimensions/test.md")
        assert result == "@Prime"
    
    def test_infer_authority_heaven(self):
        """Test authority inference for heaven layer."""
        result = infer_authority("02-heaven/01-being/test.md")
        assert result == "01-philosophy/01-constitution/philosophy-constitution.md"
    
    def test_infer_authority_vision(self):
        """Test authority inference for vision layer."""
        result = infer_authority("03-vision/01-mission/test.md")
        assert result == "02-heaven/INDEX.md"
    
    def test_infer_authority_governance(self):
        """Test authority inference for governance layer."""
        result = infer_authority("04-governance/02-standards/test.md")
        assert result == "02-heaven/INDEX.md"
    
    def test_infer_authority_default(self):
        """Test default authority inference."""
        result = infer_authority("unknown/path/test.md")
        assert result == DEFAULTS["Authority"]


class TestConstants:
    """Test constant definitions."""
    
    def test_required_keys_defined(self):
        """Verify required keys are defined."""
        assert "Status" in REQUIRED_KEYS
        assert "Version" in REQUIRED_KEYS
        assert "Owner" in REQUIRED_KEYS
        assert "Authority" in REQUIRED_KEYS
    
    def test_defaults_defined(self):
        """Verify default values are defined."""
        assert DEFAULTS["Status"] == "ACTIVE"
        assert DEFAULTS["Version"] == "1.0"
        assert "@" in DEFAULTS["Owner"]  # Should be a role
        assert "philosophy" in DEFAULTS["Authority"].lower()
    
    def test_authority_map_completeness(self):
        """Verify authority map covers main directories."""
        expected_dirs = [
            "01-philosophy", "02-heaven", "03-vision",
            "04-governance", "05-actors", "06-context",
            "07-memory", "08-infrastructure"
        ]
        for dir_name in expected_dirs:
            assert dir_name in AUTHORITY_MAP
