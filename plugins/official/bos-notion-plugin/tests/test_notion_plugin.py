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
# Test Notion Plugin ≡ Test
# 内涵 ≝ {Test, Notion, Plugin}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestNotionPlugin)}
# 功能 ⊢ {Test_Notion, Notion_Plugin, Plugin_Init}
# =============================================================================

"""Tests for Notion plugin."""

from unittest.mock import Mock, patch

from bos_notion_plugin import NotionPlugin


class TestNotionPlugin:
    """Test Notion plugin functionality."""

    def test_plugin_metadata(self):
        plugin = NotionPlugin()
        meta = plugin.get_metadata()
        assert meta["id"] == "bos-notion-plugin"
        assert meta["version"] == "1.0.0"
        assert "notion" in meta["tags"]

    def test_execute_without_config(self):
        plugin = NotionPlugin()
        result = plugin.execute("get_page", page_id="test")
        assert result["status"] == "error"
        assert "notion_token" in result["error"]

    @patch("bos_notion_plugin.plugin.NotionClient")
    def test_get_page(self, mock_client_class):
        mock_page = {
            "id": "page-123",
            "url": "https://notion.so/page-123",
            "created_time": "2024-01-01T00:00:00Z",
            "last_edited_time": "2024-01-02T00:00:00Z",
        }

        mock_client = Mock()
        mock_client.pages.retrieve.return_value = mock_page
        mock_client_class.return_value = mock_client

        plugin = NotionPlugin()
        plugin.configure({"token": "secret_test"})
        result = plugin.execute("get_page", page_id="page-123")

        assert result["status"] == "success"
        assert result["page"]["id"] == "page-123"

    @patch("bos_notion_plugin.plugin.NotionClient")
    def test_search(self, mock_client_class):
        mock_response = {
            "results": [
                {
                    "id": "page-1",
                    "url": "https://notion.so/page-1",
                    "object": "page",
                }
            ]
        }

        mock_client = Mock()
        mock_client.search.return_value = mock_response
        mock_client_class.return_value = mock_client

        plugin = NotionPlugin()
        plugin.configure({"token": "secret_test"})
        result = plugin.execute("search", query="project", page_size=10)

        assert result["status"] == "success"
        assert len(result["results"]) == 1
