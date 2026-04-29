---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L2
Constraint: '[!]'
Summary: '系统接口标准 - 定义系统间通信的标准接口'
Tags:
- evolution
- genesis
- interface
- protocol
- standard
Authority: organs/D-Genesis/AGENTS.md
---

> Meta-Mechanism Reference: data/organs/memory/05-docs/docs/knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Systeminterfacestandard ≝ { ... }
```



# System Interface Standard (M12)

## 1. Definition
The System Interface Standard defines the rules and patterns for all interfaces within SharedBrain, including external APIs, internal Agent-to-Agent communication, and Model Context Protocol (MCP) integrations.

## 2. Principles (L0 Derived)
- **Contract First**: Interfaces are contracts; changes must be negotiated and versioned.
- **Interoperability**: Systems must be able to exchange information with minimal friction.
- **Security by Default**: All interfaces must be authenticated and authorized (Zero Trust).
- **Idempotency**: Operations should be safe to retry.

## 3. Interface Types

### 3.1 MCP (Model Context Protocol)
- **Usage**: Primary interface for LLM/Agent tools and resources.
- **Standard**: Must follow the official MCP specification.
- **Requirement**: All tools must provide a JSON schema description.

### 3.2 Inter-Agent Communication (IAC)
- **Usage**: Communication between Workers/Agents (e.g., Pantheon dispatch).
- **Format**: JSON-RPC 2.0 over `03-Organs/01-hive/` (Async) or Direct Call (Sync).
- **Schema**:
  ```json
  {
    "jsonrpc": "2.0",
    "method": "agent.action",
    "params": { ... },
    "id": "uuid"
  }
  ```

### 3.3 External API
- **Usage**: Integration with external services (GitHub, Linear, etc.).
- **Style**: RESTful or GraphQL.
- **Auth**: Bearer Token or API Key.

## 4. Requirements
1.  **Versioning**: All interfaces must be versioned (e.g., `v1`, `2026-02`).
2.  **Documentation**: OpenAPI (Swagger) or MCP Schema is mandatory.
3.  **Validation**: Inputs must be strictly validated against schema.
4.  **Error Handling**: Return standard error codes and descriptive messages.

## 5. Implementation Guidance
- Use `SkillForge` to generate MCP tool definitions.
- Use `FlowEngine` to orchestrate IAC flows.

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
