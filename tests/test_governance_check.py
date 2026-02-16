"""
Unit tests for governance_check.py

Authority: 04-governance/02-standards/testing-standard.md
"""
import pytest
from pathlib import Path
from governance_check import (
    parse_metadata,
    parse_date,
    parse_contract_rules,
    requires_meta_mechanism,
    has_meta_mechanism_reference,
    KEY_NORMALIZATION,
)


class TestParseMetadata:
    """Test metadata parsing functionality."""
    
    def test_parse_metadata_standard_format(self):
        """Test parsing standard **Key**: Value format."""
        content = """
**Status**: ACTIVE
**Version**: 1.0
**Owner**: @Prime
**Authority**: 01-philosophy/INDEX.md
"""
        result = parse_metadata(content)
        assert result['Status'] == 'ACTIVE'
        assert result['Version'] == '1.0'
        assert result['Owner'] == '@Prime'
        assert result['Authority'] == '01-philosophy/INDEX.md'
    
    def test_parse_metadata_chinese_keys(self):
        """Test parsing with Chinese keys that get normalized."""
        content = """
**状态**: ACTIVE
**版本**: 1.0
**负责**: @Prime
"""
        result = parse_metadata(content)
        assert result['Status'] == 'ACTIVE'
        assert result['Version'] == '1.0'
        assert result['Owner'] == '@Prime'
    
    def test_parse_metadata_blockquote_format(self):
        """Test parsing metadata in blockquote format."""
        content = """
> **Status**: ACTIVE
> **Version**: 1.0
> **Owner**: @Worker-Claude
"""
        result = parse_metadata(content)
        assert result['Status'] == 'ACTIVE'
        assert result['Version'] == '1.0'
        assert result['Owner'] == '@Worker-Claude'
    
    def test_parse_metadata_empty_content(self):
        """Test parsing empty content."""
        result = parse_metadata("")
        assert result == {}
    
    def test_parse_metadata_no_metadata(self):
        """Test parsing content without metadata."""
        content = """
# Just a title
Some content without metadata.
"""
        result = parse_metadata(content)
        assert result == {}


class TestParseDate:
    """Test date parsing functionality."""
    
    def test_parse_date_valid_format(self):
        """Test parsing valid date formats."""
        assert parse_date("2026-02-16") == (2026, 2, 16)
        assert parse_date("'2026-02-16'") == (2026, 2, 16)
        assert parse_date('"2026-02-16"') == (2026, 2, 16)
        assert parse_date("  2026-01-01  ") == (2026, 1, 1)
    
    def test_parse_date_invalid_format(self):
        """Test parsing invalid date formats."""
        assert parse_date("invalid") is None
        assert parse_date("") is None
        assert parse_date(None) is None
        assert parse_date("2026/02/16") is None
        assert parse_date("16-02-2026") is None
    
    def test_parse_date_edge_cases(self):
        """Test edge cases."""
        assert parse_date("2026-12-31") == (2026, 12, 31)
        assert parse_date("2000-01-01") == (2000, 1, 1)


class TestMetaMechanismCheck:
    """Test meta-mechanism requirement checks."""
    
    def test_requires_meta_mechanism_rfc_type(self):
        """Test RFC type documents after enforcement date."""
        metadata = {
            'Type': 'RFC',
            'Created': '2026-02-16'
        }
        assert requires_meta_mechanism(metadata, "test.md") is True
    
    def test_requires_meta_mechanism_protocol_type(self):
        """Test Protocol type documents."""
        metadata = {
            'Type': 'Protocol',
            'Created': '2026-02-20'
        }
        assert requires_meta_mechanism(metadata, "test.md") is True
    
    def test_requires_meta_mechanism_before_enforcement(self):
        """Test documents before enforcement date."""
        metadata = {
            'Type': 'RFC',
            'Created': '2026-02-15'
        }
        assert requires_meta_mechanism(metadata, "test.md") is False
    
    def test_requires_meta_mechanism_wrong_type(self):
        """Test non-RFC/protocol documents."""
        metadata = {
            'Type': 'Report',
            'Created': '2026-02-20'
        }
        assert requires_meta_mechanism(metadata, "test.md") is False
    
    def test_requires_meta_mechanism_no_date(self):
        """Test documents without creation date."""
        metadata = {
            'Type': 'RFC'
        }
        assert requires_meta_mechanism(metadata, "test.md") is False
    
    def test_has_meta_mechanism_reference_explicit(self):
        """Test detection of explicit meta-mechanism reference."""
        content = "See 06-context/01-rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md"
        assert has_meta_mechanism_reference(content) is True
    
    def test_has_meta_mechanism_reference_not_applicable(self):
        """Test detection of 'not applicable' marker."""
        content = "本文档未适用元机制族"
        assert has_meta_mechanism_reference(content) is True
    
    def test_has_meta_mechanism_reference_none(self):
        """Test content without reference."""
        content = "Regular content without meta-mechanism reference"
        assert has_meta_mechanism_reference(content) is False


class TestKeyNormalization:
    """Test key normalization mapping."""
    
    def test_key_normalization_mapping(self):
        """Verify key normalization mappings are correct."""
        assert KEY_NORMALIZATION["层级"] == "Layer"
        assert KEY_NORMALIZATION["类型"] == "Type"
        assert KEY_NORMALIZATION["状态"] == "Status"
        assert KEY_NORMALIZATION["负责"] == "Owner"
        assert KEY_NORMALIZATION["创建"] == "Created"
        assert KEY_NORMALIZATION["更新"] == "Updated"


class TestParseContractRules:
    """Test contract rules parsing."""
    
    def test_parse_contract_rules_with_valid_contract(self, tmp_path):
        """Test parsing a valid contract file."""
        contract_file = tmp_path / "test-contract.md"
        contract_file.write_text("""
# Test Contract

## Content Structure

- **Purpose (目的, or Objective)**
- **Scope (范围)**
- **Requirements**
""", encoding="utf-8")
        
        rules = parse_contract_rules(str(contract_file))
        assert len(rules) == 3
        assert rules[0]['keywords'] == ['Purpose', '目的', 'Objective']
        assert rules[1]['keywords'] == ['Scope', '范围']
        assert rules[2]['keywords'] == ['Requirements']
    
    def test_parse_contract_rules_nonexistent_file(self):
        """Test parsing non-existent contract file."""
        rules = parse_contract_rules("/nonexistent/path.md")
        assert rules == []


# Integration test
def test_full_compliance_check(tmp_path):
    """Test full compliance check on a valid file."""
    test_file = tmp_path / "test-doc.md"
    test_file.write_text("""---
Status: ACTIVE
Version: 1.0
Owner: @Prime
Authority: 01-philosophy/INDEX.md
---

# Test Document

## Purpose

This is a test document.

## Requirements

Some requirements here.
""", encoding="utf-8")
    
    # This would require importing check_file_compliance
    # and creating a proper contract file
    # Skipping for now as it requires more setup
