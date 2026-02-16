"""
Unit tests for task_scanner.py

Authority: 04-governance/02-standards/testing-standard.md
"""
import pytest
from task_scanner import ACTIVE_STATUSES, TABLE_ROW_REGEX


class TestConstants:
    """Test constant definitions."""
    
    def test_active_statuses_defined(self):
        """Verify active status markers are defined."""
        assert "🔄" in ACTIVE_STATUSES
        assert ACTIVE_STATUSES["🔄"] == "IN_PROGRESS"
        assert "⏳" in ACTIVE_STATUSES
        assert ACTIVE_STATUSES["⏳"] == "PENDING"
    
    def test_table_row_regex_matches_valid_row(self):
        """Test regex matches valid table rows."""
        test_row = "| T-001 | Test Task | 🔄 进行中 | @Worker-Claude |"
        match = TABLE_ROW_REGEX.match(test_row)
        assert match is not None
        assert match.group(1).strip() == "T-001"
        assert match.group(2).strip() == "Test Task"
        assert match.group(3).strip() == "🔄 进行中"
        assert match.group(4).strip() == "@Worker-Claude"
    
    def test_table_row_regex_no_match_invalid(self):
        """Test regex doesn't match invalid rows."""
        assert TABLE_ROW_REGEX.match("Not a table row") is None
        assert TABLE_ROW_REGEX.match("# Heading") is None
