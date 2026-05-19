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
# Test Capability Catalog ≡ Test
# 内涵 ≝ {Test, Capability, Catalog}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestCapabilityCatalog)}
# 功能 ⊢ {Test_Capability, Capability_Catalog, Catalog_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from organs.D_Execution.organs.engine.capability_catalog import Capability, CapabilityCatalog


class TestRegisterAndGet:
    def test_register_and_get(self):
        cat = CapabilityCatalog()
        cap = Capability(id="test-1", name="Test", source="local")
        cat.register(cap)
        assert cat.get("test-1") is cap

    def test_get_nonexistent(self):
        cat = CapabilityCatalog()
        assert cat.get("nope") is None

    def test_duplicate_overwrites(self):
        cat = CapabilityCatalog()
        cap1 = Capability(id="x", name="First", source="local")
        cap2 = Capability(id="x", name="Second", source="local")
        cat.register(cap1)
        cat.register(cap2)
        assert cat.get("x").name == "Second"
        assert len(cat) == 1


class TestDiscover:
    def test_discover_by_query(self):
        cat = CapabilityCatalog()
        cat.register(
            Capability(id="a", name="Code Analyzer", source="local", description="Analyzes code")
        )
        cat.register(
            Capability(id="b", name="Doc Writer", source="local", description="Writes docs")
        )
        results = cat.discover(query="code")
        assert len(results) == 1
        assert results[0].id == "a"

    def test_discover_by_tags(self):
        cat = CapabilityCatalog()
        cat.register(Capability(id="a", name="A", source="local", tags=["llm", "fast"]))
        cat.register(Capability(id="b", name="B", source="local", tags=["tool"]))
        results = cat.discover(tags=["llm"])
        assert len(results) == 1
        assert results[0].id == "a"

    def test_discover_by_source(self):
        cat = CapabilityCatalog()
        cat.register(Capability(id="a", name="A", source="synapse"))
        cat.register(Capability(id="b", name="B", source="mcp"))
        results = cat.discover(source="mcp")
        assert len(results) == 1
        assert results[0].id == "b"

    def test_discover_combined(self):
        cat = CapabilityCatalog()
        cat.register(Capability(id="a", name="Claude LLM", source="synapse", tags=["llm"]))
        cat.register(Capability(id="b", name="Claude Tool", source="mcp", tags=["llm"]))
        results = cat.discover(query="claude", source="synapse")
        assert len(results) == 1
        assert results[0].id == "a"


class TestSynapseAndMcp:
    def test_register_synapse(self):
        cat = CapabilityCatalog()
        cap = cat.register_synapse_driver(
            "anthropic", {"name": "Claude", "description": "Anthropic LLM"}
        )
        assert cap.id == "synapse:anthropic"
        assert cap.source == "synapse"

    def test_register_mcp(self):
        cat = CapabilityCatalog()
        cap = cat.register_mcp_tool(
            "read_file", {"name": "Read File", "description": "Reads a file"}
        )
        assert cap.id == "mcp:read_file"
        assert cap.source == "mcp"

    def test_list_by_source(self):
        cat = CapabilityCatalog()
        cat.register_synapse_driver("a", {"name": "A"})
        cat.register_mcp_tool("b", {"name": "B"})
        cat.register_mcp_tool("c", {"name": "C"})
        assert len(cat.list_by_source("mcp")) == 2
        assert len(cat.list_by_source("synapse")) == 1


class TestUnregister:
    def test_unregister_existing(self):
        cat = CapabilityCatalog()
        cat.register(Capability(id="x", name="X", source="local"))
        assert cat.unregister("x") is True
        assert cat.get("x") is None

    def test_unregister_nonexistent(self):
        cat = CapabilityCatalog()
        assert cat.unregister("nope") is False


class TestAgentCard:
    def test_to_agent_card(self):
        cat = CapabilityCatalog()
        cat.register(Capability(id="a", name="A", source="local", tags=["t1"]))
        cat.register(Capability(id="b", name="B", source="mcp", tags=["t2"]))
        card = cat.to_agent_card()
        assert card["total"] == 2
        assert len(card["capabilities"]) == 2
        ids = {c["id"] for c in card["capabilities"]}
        assert ids == {"a", "b"}
