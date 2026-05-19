---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: MCP Gateway & Skill Standard (TRK-029-SYS)

## Phase 1: Skill Standard & Registry [checkpoint: b5f343e]
- [x] Task: Create top-level `skills/` (df1d51b) directory and `.skill` (Markdown) template.
- [x] Task: Implement `SkillLoader` (df1d51b) in `nucleus/Z_Core/L0_Genome/skill_loader.py`.
    - [ ] Support parsing Markdown frontmatter and JSON tool schemas.
- [x] Task: TDD - Verify loading (df1d51b) and validation of a `.skill` file.
- [x] Task: Conductor - User Manual Verification .Phase 1 (b5f343e): Skills' (Protocol in workflow.md)

## Phase 2: MCP Server [checkpoint: 895fdfe] (The Gateway)
- [x] Task: Implement `BOS-MCP-Server` (70815a1) in `organs/D_Gateway/organs/mcp_server.py`.
    - [ ] Use `mcp` Python SDK to expose FactGraph URIs.
    - [ ] Support `stdio` transport for local integration.
- [x] Task: Register `BOS-MCP-Server` (70815a1) as a system service.
- [x] Task: TDD - Verify that an external client (70815a1) can list B-OS tools.
- [x] Task: Conductor - User Manual Verification .Phase 2 (895fdfe): Server' (Protocol in workflow.md)

## Phase 3: MCP Client & Proxy [checkpoint: d53c8b5]
- [x] Task: Implement `MCPClientManager` (d71a9d4) in `nucleus/Z_Microkernel/infrastructure/mcp_client.py`.
    - [ ] Dynamic connection to external servers defined in `config/plugins/mcp_servers.yaml`.
- [x] Task: Implement `SynapseProxy` (d71a9d4) middleware for `SovereignShield` auditing.
- [x] Task: TDD - Verify external (d71a9d4) tool execution through the proxy.
- [x] Task: Conductor - User Manual Verification .Phase 3 (d53c8b5): Client' (Protocol in workflow.md)

## Phase 4: Legacy Migration [checkpoint: 0da660a]
- [x] Task: Create `bin/ops/migrate_to_skill.py` (271f95b) auto-converter script.
- [x] Task: Migrate core tools (271f95b) (FileRead, Grep, MemoryQuery) to the new format.
- [x] Task: Final integration test (271f95b): End-to-end flow using standardized skills.
- [x] Task: Conductor - User Manual Verification .Phase 4 (0da660a): Migration' (Protocol in workflow.md)
