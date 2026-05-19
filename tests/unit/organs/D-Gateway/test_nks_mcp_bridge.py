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
# Test Nks Mcp Bridge ≡ Test
# 内涵 ≝ {Test, Nks, Mcp, Bridge}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestNksMcpBridge)}
# 功能 ⊢ {Test_Nks, Nks_Mcp, Mcp_Init}
# =============================================================================

"""
Unit tests for NKSMCPBridge — covers importable stubs, tool definitions,
execute_tool dispatch, and error handling.
"""
from unittest.mock import MagicMock

# ---------------------------------------------------------------------------
# Ensure the module can be imported even without base_membrane installed.
# The import guard in nks_mcp_bridge.py provides stub classes.
# ---------------------------------------------------------------------------


class TestNKSMCPBridgeImport:
    def test_module_importable_without_nks_deps(self):
        """nks_mcp_bridge must be importable even if base_membrane is missing."""
        import organs.D_Gateway.organs.nks_mcp_bridge as mod  # noqa: F401


class TestNKSMCPBridgeWithStubs:
    """Tests that use stub NKS classes so the bridge can be instantiated."""

    def _make_bridge(self):
        """Create an NKSMCPBridge with fully mocked dependencies."""
        from organs.D_Gateway.organs.nks_mcp_bridge import NKSMCPBridge

        graph_store = MagicMock()
        query_engine = MagicMock()
        impact_analyzer = MagicMock()

        bridge = NKSMCPBridge(
            graph_store=graph_store,
            query_engine=query_engine,
            impact_analyzer=impact_analyzer,
        )
        # mark as initialized to skip lazy-init path
        bridge._initialized = True
        return bridge, graph_store, query_engine, impact_analyzer

    def _make_entity(self, name="foo", eid="func:foo", etype="function"):
        """Create a mock Entity with proper attributes for _entity_to_dict."""
        entity = MagicMock()
        entity.entity_id = eid
        entity.name = name
        entity.properties = {"type": etype}
        entity.source_files = ["src/foo.py"]
        entity.is_canonical = True
        return entity

    # -------------------------------------------------------------------------
    # Tool definitions
    # -------------------------------------------------------------------------

    def test_get_tool_definitions_returns_list(self):
        bridge, *_ = self._make_bridge()
        tools = bridge.get_tool_definitions()
        assert isinstance(tools, list)
        assert len(tools) >= 5  # at least 5 tools defined
        names = {t["name"] for t in tools}
        assert "nks_query_entity" in names
        assert "nks_get_call_graph" in names
        assert "nks_analyze_change_impact" in names
        assert "nks_get_file_architecture" in names
        assert "nks_find_related_entities" in names

    # -------------------------------------------------------------------------
    # execute_tool
    # -------------------------------------------------------------------------

    def test_execute_tool_unknown_returns_error(self):
        bridge, *_ = self._make_bridge()
        result = bridge.execute_tool("unknown_tool", {})
        assert result.get("status") == "error"

    # -------------------------------------------------------------------------
    # _handle_query_entity
    # -------------------------------------------------------------------------

    def test_handle_query_entity_no_entity_type(self):
        bridge, graph_store, *_ = self._make_bridge()
        graph_store.search_entities.return_value = []
        result = bridge._handle_query_entity({"name_pattern": "foo%"})
        assert result["status"] == "success"
        assert result["count"] == 0

    def test_handle_query_entity_with_entity_type(self):
        """Covers line 298: property_filter built when entity_type is provided."""
        bridge, graph_store, *_ = self._make_bridge()
        entity = self._make_entity()
        graph_store.search_entities.return_value = [entity]
        result = bridge._handle_query_entity({"name_pattern": "%", "entity_type": "function"})
        assert result["status"] == "success"
        assert result["count"] == 1
        # Verify the property filter was passed
        call_kwargs = graph_store.search_entities.call_args[1]
        assert call_kwargs.get("property_filter") == {"type": "function"}

    def test_handle_query_entity_returns_entities(self):
        bridge, graph_store, *_ = self._make_bridge()
        entity = self._make_entity()
        graph_store.search_entities.return_value = [entity]
        result = bridge._handle_query_entity({"name_pattern": "foo%", "limit": 5})
        assert result["status"] == "success"
        assert result["count"] == 1
        assert result["entities"][0]["name"] == "foo"

    # -------------------------------------------------------------------------
    # _handle_get_call_graph
    # -------------------------------------------------------------------------

    def test_handle_get_call_graph_missing_function_name(self):
        """Covers line 327: error when function_name not provided."""
        bridge, *_ = self._make_bridge()
        result = bridge._handle_get_call_graph({})
        assert result["status"] == "error"
        assert "function_name" in result["message"]

    def test_handle_get_call_graph_upstream_direction(self):
        """Covers line 332: upstream → incoming mapping."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()
        function_entity = self._make_entity()
        graph_store.find_entity_by_name.return_value = function_entity
        query_engine.get_call_graph.return_value = {}
        bridge._handle_get_call_graph({"function_name": "foo", "direction": "upstream"})
        call_kwargs = query_engine.get_call_graph.call_args[1]
        assert call_kwargs["direction"] == "incoming"

    def test_handle_get_call_graph_downstream_direction(self):
        """Covers line 334: downstream → outgoing mapping."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()
        function_entity = self._make_entity()
        graph_store.find_entity_by_name.return_value = function_entity
        query_engine.get_call_graph.return_value = {}
        bridge._handle_get_call_graph({"function_name": "foo", "direction": "downstream"})
        call_kwargs = query_engine.get_call_graph.call_args[1]
        assert call_kwargs["direction"] == "outgoing"

    def test_handle_get_call_graph_function_not_found(self):
        """Covers line 339: error when function entity not found."""
        bridge, graph_store, *_ = self._make_bridge()
        graph_store.find_entity_by_name.return_value = None
        result = bridge._handle_get_call_graph({"function_name": "nonexistent"})
        assert result["status"] == "error"
        assert "nonexistent" in result["message"]

    def test_handle_get_call_graph_value_error(self):
        """Covers lines 351-352: ValueError from get_call_graph."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()
        function_entity = self._make_entity()
        graph_store.find_entity_by_name.return_value = function_entity
        query_engine.get_call_graph.side_effect = ValueError("bad depth")
        result = bridge._handle_get_call_graph({"function_name": "foo"})
        assert result["status"] == "error"
        assert "bad depth" in result["message"]

    def test_handle_get_call_graph_success_empty_graph(self):
        """Covers line 366: success return with empty graph."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()
        function_entity = self._make_entity()
        graph_store.find_entity_by_name.return_value = function_entity
        query_engine.get_call_graph.return_value = {}
        result = bridge._handle_get_call_graph({"function_name": "foo"})
        assert result["status"] == "success"
        assert result["node_count"] == 0

    def test_handle_get_call_graph_success_with_nodes(self):
        """Covers lines 356-365: node processing in call graph."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()
        function_entity = self._make_entity()
        graph_store.find_entity_by_name.return_value = function_entity

        node = MagicMock()
        node.entity = self._make_entity(name="bar")
        node.depth = 1
        node.callers = []
        node.callees = []

        query_engine.get_call_graph.return_value = {"node1": node}
        result = bridge._handle_get_call_graph({"function_name": "foo"})
        assert result["status"] == "success"
        assert result["node_count"] == 1

    # -------------------------------------------------------------------------
    # _handle_analyze_change_impact
    # -------------------------------------------------------------------------

    def test_handle_analyze_change_impact_no_files(self):
        """Error when changed_files is empty."""
        bridge, *_ = self._make_bridge()
        result = bridge._handle_analyze_change_impact({})
        assert result["status"] == "error"

    def test_handle_analyze_change_impact_success(self):
        """Covers lines 388-434: full analyze_change_impact path."""
        bridge, graph_store, query_engine, impact_analyzer = self._make_bridge()

        report = MagicMock()
        report.changed_entities = [self._make_entity("foo", "func:foo")]
        report.direct_impacts = [self._make_entity("bar", "func:bar")]
        report.transitive_impacts = []
        report.suggested_tests = {"test_foo.py"}
        report.dependency_chains = [["foo", "bar"]]
        report.risk_score = 0.6

        impact_analyzer.analyze_file_change.return_value = report
        result = bridge._handle_analyze_change_impact(
            {
                "changed_files": ["src/foo.py"],
                "change_description": "refactor",
            }
        )
        assert result["status"] == "success"
        assert result["summary"]["risk_level"] == "HIGH"

    def test_handle_analyze_change_impact_file_error_continues(self):
        """Error on one file should be silently skipped."""
        bridge, graph_store, query_engine, impact_analyzer = self._make_bridge()
        impact_analyzer.analyze_file_change.side_effect = OSError("no file")
        result = bridge._handle_analyze_change_impact({"changed_files": ["missing.py"]})
        assert result["status"] == "success"
        assert result["summary"]["risk_score"] == 0.0

    def test_handle_analyze_change_impact_risk_levels(self):
        """Test all risk level thresholds: CRITICAL ≥0.8, MEDIUM ≥0.4, LOW ≥0.2, MINIMAL."""
        bridge, graph_store, query_engine, impact_analyzer = self._make_bridge()

        for score, expected in [
            (0.9, "CRITICAL"),
            (0.7, "HIGH"),
            (0.5, "MEDIUM"),
            (0.3, "LOW"),
            (0.1, "MINIMAL"),
        ]:
            report = MagicMock()
            report.changed_entities = []
            report.direct_impacts = []
            report.transitive_impacts = []
            report.suggested_tests = set()
            report.dependency_chains = []
            report.risk_score = score
            impact_analyzer.analyze_file_change.return_value = report
            result = bridge._handle_analyze_change_impact({"changed_files": ["src/x.py"]})
            assert result["summary"]["risk_level"] == expected

    # -------------------------------------------------------------------------
    # _handle_get_file_architecture
    # -------------------------------------------------------------------------

    def test_handle_get_file_architecture_no_path(self):
        """Covers line 467: error when file_path is empty."""
        bridge, *_ = self._make_bridge()
        result = bridge._handle_get_file_architecture({})
        assert result["status"] == "error"

    def test_handle_get_file_architecture_no_candidates(self):
        """Covers lines 473-480: empty candidates returns success with empty data."""
        bridge, graph_store, *_ = self._make_bridge()
        graph_store.get_candidate_entities.return_value = []
        result = bridge._handle_get_file_architecture({"file_path": "src/foo.py"})
        assert result["status"] == "success"
        assert result["entities"] == []

    def test_handle_get_file_architecture_with_canonical_entities(self):
        """Covers lines 486-499: canonical entity collection and relation fetching."""
        bridge, graph_store, *_ = self._make_bridge()

        candidate = MagicMock()
        candidate.name = "foo"

        canonical = self._make_entity("foo", "func:foo")

        graph_store.get_candidate_entities.return_value = [candidate]
        graph_store.find_entity_by_name.return_value = canonical
        graph_store.get_relations_for_entity.return_value = []

        result = bridge._handle_get_file_architecture({"file_path": "src/foo.py"})
        assert result["status"] == "success"
        assert result["entity_count"] == 1

    # -------------------------------------------------------------------------
    # _handle_find_related_entities
    # -------------------------------------------------------------------------

    def test_handle_find_related_entities_no_name(self):
        """Covers line 556: error when entity_name is empty."""
        bridge, *_ = self._make_bridge()
        result = bridge._handle_find_related_entities({})
        assert result["status"] == "error"

    def test_handle_find_related_entities_not_found(self):
        """Covers lines 560-564: error when entity not found."""
        bridge, graph_store, *_ = self._make_bridge()
        graph_store.find_entity_by_name.return_value = None
        result = bridge._handle_find_related_entities({"entity_name": "ghost"})
        assert result["status"] == "error"
        assert "ghost" in result["message"]

    def test_handle_find_related_entities_value_error(self):
        """Covers lines 573-574: ValueError from get_neighbors."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()
        graph_store.find_entity_by_name.return_value = self._make_entity()
        query_engine.get_neighbors.side_effect = ValueError("bad query")
        result = bridge._handle_find_related_entities({"entity_name": "foo"})
        assert result["status"] == "error"

    def test_handle_find_related_entities_success_empty(self):
        """Covers lines 580-596: empty neighbors returns success."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()
        graph_store.find_entity_by_name.return_value = self._make_entity()
        query_engine.get_neighbors.return_value = []
        result = bridge._handle_find_related_entities({"entity_name": "foo"})
        assert result["status"] == "success"
        assert result["related_count"] == 0

    def test_handle_find_related_entities_with_neighbors(self):
        """Covers lines 581-599: neighbor processing with grouping."""
        bridge, graph_store, query_engine, *_ = self._make_bridge()

        center = self._make_entity("foo", "func:foo")
        neighbor = self._make_entity("bar", "func:bar")

        graph_store.find_entity_by_name.return_value = center
        relation = MagicMock()
        relation.relation_id = "rel1"
        relation.relation_type = "calls"
        relation.confidence = 0.9
        relation.source_id = "func:foo"  # matches center.entity_id for "outgoing"

        query_engine.get_neighbors.return_value = [(neighbor, relation)]
        result = bridge._handle_find_related_entities({"entity_name": "foo"})
        assert result["status"] == "success"
        assert result["related_count"] == 1

    # -------------------------------------------------------------------------
    # ping / health
    # -------------------------------------------------------------------------

    def test_ping_returns_true(self):
        bridge, graph_store, query_engine, impact_analyzer = self._make_bridge()
        graph_store.ping.return_value = True
        query_engine.ping.return_value = True
        impact_analyzer.ping.return_value = True
        assert bridge.ping() is True

    def test_ping_returns_false_when_store_down(self):
        bridge, graph_store, query_engine, impact_analyzer = self._make_bridge()
        graph_store.ping.return_value = False
        query_engine.ping.return_value = True
        impact_analyzer.ping.return_value = True
        assert bridge.ping() is False

    def test_entity_to_dict(self):
        bridge, *_ = self._make_bridge()
        entity = MagicMock()
        entity.entity_id = "func:bar"
        entity.name = "bar"
        entity.properties = {"type": "function"}
        entity.source_files = ["src/bar.py"]
        entity.is_canonical = True
        result = bridge._entity_to_dict(entity)
        assert result["name"] == "bar"
        assert result["type"] == "function"

    # -------------------------------------------------------------------------
    # MCP protocol handlers
    # -------------------------------------------------------------------------

    def test_handle_mcp_list_tools(self):
        bridge, *_ = self._make_bridge()
        result = bridge._handle_mcp_list_tools({})
        assert "tools" in result

    def test_handle_mcp_call_tool(self):
        bridge, graph_store, query_engine, _ = self._make_bridge()
        graph_store.search_entities.return_value = []
        result = bridge._handle_mcp_call_tool(
            {"name": "nks_query_entity", "parameters": {"name_pattern": "test%"}}
        )
        assert isinstance(result, dict)

    def test_handle_mcp_call_tool_missing_name(self):
        """Covers lines 623-624: error when tool name is missing."""
        bridge, *_ = self._make_bridge()
        result = bridge._handle_mcp_call_tool({})
        assert result["status"] == "error"
