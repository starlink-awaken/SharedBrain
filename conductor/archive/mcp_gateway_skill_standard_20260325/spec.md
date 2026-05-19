---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: 生态接轨 (MCP Gateway & Skill Standard)

## Overview
To integrate B-OS with the wider AI ecosystem, we must adopt standard protocols for tools and skills. This track implements the Model Context Protocol (MCP) as a first-class citizen and defines a unified, portable Skill standard for B-OS.

## Functional Requirements
- **Unified Skill Standard**: 
    - Definition: A `.skill` file (Markdown) containing frontmatter metadata, a domain-specific system prompt, and JSON Schema tool definitions.
    - Registry: A top-level `skills/` directory acting as the system-wide capability store.
- **B-OS MCP Server**:
    - Expose `D_Memory` (FactGraph query) and `D_Execution` (Task dispatch) via MCP.
    - Support Stdio and HTTP transports.
- **B-OS MCP Client**:
    - Allow B-OS agents to connect to external MCP servers (e.g., Brave Search, GitHub).
    - Configuration-driven server management.
- **Secure Synapse Proxy**:
    - All MCP traffic (inbound/outbound) must be audited by `SovereignShield`.
    - Implement rate-limiting and semantic filtering for external tool calls.
- **Legacy Auto-Converter**:
    - A utility to wrap existing Python-based 'Stub' tools in the new `.skill` container format.

## Non-Functional Requirements
- **Interoperability**: B-OS skills must be usable by other MCP-compliant clients (e.g., Cursor, Claude Desktop).
- **Performance**: MCP message overhead should be <10ms for local stdio transport.

## Acceptance Criteria
- [ ] `skills/` directory contains at least 3 migrated core skills.
- [ ] B-OS can successfully call an external MCP server tool.
- [ ] An external agent (e.g., this CLI) can query B-OS FactGraph via the B-OS MCP Server.
- [ ] TUI Dashboard displays active MCP connections and audited tool calls.
