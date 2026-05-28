---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-27
Updated: '2026-05-27'
Layer: L2
Domain: product-strategy
Summary: Design for replacing BosMcpServer's heuristic tool routing with registry-based dispatch and normalized MCP error responses.
---

# SharedBrain MCP Server Registry Dispatch Hardening Design

## 🗺️ 位置与职责

本设计定义 `organs/D_Gateway/organs/mcp_server.py` 的一次小型硬化波次：把 `BosMcpServer.handle_tool_call()` 从当前的启发式伪 URI 路由，收紧为基于现有 `mcp_tools.py` typed registry 的显式 dispatch adapter，并统一错误返回面。

目标不是重写 MCP 全栈，也不是重构所有 tool handlers，而是稳定 MCP server 边界，让 tool invocation 的成功/失败语义能被测试和上层调用方可靠依赖。

## 📁 路由表

- target server module：`../../../organs/D_Gateway/organs/mcp_server.py`
- existing typed registry：`../../../organs/D_Gateway/organs/mcp_tools.py`
- current focused unit tests：`../../../tests/unit/organs/D-Gateway/test_mcp_server.py`
- adjacent MCP test surfaces：`../../../tests/unit/organs/D-Gateway/test_mcp_server_response_format.py`

## ✍️ 操作规范

- 优先复用现有 `build_default_registry()` / `MCPToolRegistry`，不额外发明第二套 routing truth。
- `BosMcpServer` 保持薄 adapter 身份：接收 tool name + arguments，委派给 registry handler，并规范化结果与错误。
- 不在本轮引入新的持久化 metadata、tool manifest 格式或 URI mapping 文件。
- 不把这次硬化扩展到 HTTP transport、auth、governance gate 或 `MCPServerManager` 生命周期。

## 🔗 依赖关系

- 依赖 `organs/D_Gateway/organs/mcp_tools.py:201-223,741-820` 已存在可复用的 typed registry
- 依赖 `tests/unit/organs/D-Gateway/test_mcp_server.py` 已覆盖 `BosMcpServer` 的基础行为
- 依赖 `organs/D_Gateway/organs/mcp_server.py:98-120` 当前仍使用 `bos://ext/tool/{name}` 伪 URI

## 1. Problem

当前 `BosMcpServer.handle_tool_call()` 的核心路径仍是：

1. 接收 `name` 和 `arguments`
2. 拼出 `bos://ext/tool/{name}` 伪 URI
3. 直接调用 `Router.call_async(uri, arguments)`
4. 出错时返回：
   - `{"status": "error", "message": str(e)}`

这带来 3 个问题：

1. **routing truth 不一致**
   - MCP server 旁边其实已经有 `build_default_registry()` 和 `MCPToolRegistry`
   - 但 `handle_tool_call()` 仍绕过这套 registry，改用启发式伪 URI
2. **错误来源被压平**
   - unknown tool、参数缺失、handler runtime failure 目前都容易退化成同一类 `str(e)` 风格错误
3. **测试语义不够稳定**
   - 现有 `test_mcp_server.py` 仍在围绕 `Router.call_async` 打补丁
   - 这会让测试更像在适配历史实现，而不是锁住理想的 MCP server 边界

## 2. Scope assumption

用户已明确选择：

> **candidate: mcp_server_routing**

并进一步选择：

> **scope: routing_plus_errors**

以及：

> **truth source: existing_registry**

因此本轮范围固定为：

- `handle_tool_call()` 改为基于现有 registry dispatch
- 统一 unknown tool / 参数错误 / handler 异常的错误返回面
- 通过 focused unit tests 锁住行为
- 不扩成新的 registry metadata 设计或 MCP packet 重构

## 3. Approaches considered

### Approach A — registry dispatch adapter (**recommended**)

- `BosMcpServer` 构造/缓存 `build_default_registry()`
- `handle_tool_call()` 直接查 registry 并 dispatch
- 统一把 `_ParamError`、unknown tool、runtime failure 规范化为稳定响应

**优点：**

- 直接复用现有 truth source
- 改动边界清晰
- 能显著提高 unit-test 可表达性

**缺点：**

- 仍然依赖当前 `mcp_tools.py` handler 风格，而不是更强类型的响应模型

### Approach B — registry + explicit action metadata

- 在 A 基础上，再为 registry entry 引入更显式的 action / URI metadata

**优点：**

- 未来更利于审计与治理

**缺点：**

- 这会把本轮从 server hardening 扩到 registry redesign
- 超出当前用户选择的 `existing_registry`

### Approach C — minimal error-surface hardening only

- 保留伪 URI 路径，只统一错误返回面

**优点：**

- 最快

**缺点：**

- routing truth 仍然分裂
- 无法真正解决当前测试和实现边界不一致的问题

## 4. Design decision

采用 **Approach A**。

本轮的核心不是让 `mcp_server.py` 更“聪明”，而是让它变成一个稳定的 adapter：

- 以现有 registry 为真值
- 把调用边界收紧到 deterministic dispatch
- 把错误返回面从随意字符串整理为稳定 shape

## 5. Target behavior

### 5.1 Success path

当 `name` 在 registry 中命中时：

1. `BosMcpServer` 使用统一 context 调用 registry handler
2. handler 的结果被直接返回或包装成稳定对象
3. 不再走 `bos://ext/tool/{name}` 伪 URI

### 5.2 Unknown tool

当 `name` 未注册时：

- 返回稳定错误对象，明确表达 `unknown_tool`
- 不再让 unknown tool 进入伪 URI 路径再失败

### 5.3 Parameter / contract error

当 handler 抛出 `_ParamError` 时：

- 返回稳定错误对象，明确表达参数缺失/不合法
- 错误类型与 unknown tool、runtime failure 区分开

### 5.4 Handler runtime failure

当 handler 内部抛出其他异常时：

- 返回稳定错误对象，明确表达 handler 执行失败
- 保留失败信息，但不再只暴露未分类的 `str(e)`

## 6. File-by-file design

### 6.1 `organs/D_Gateway/organs/mcp_server.py`

应新增/调整：

- registry 的懒加载或实例级缓存
- `handle_tool_call()` 的 registry lookup + dispatch
- 统一 MCP tool-call context 构造
- 规范化错误返回 helper

应删除/弱化：

- `bos://ext/tool/{name}` 伪 URI 拼装作为主路径
- 把所有异常折叠成 `{"status": "error", "message": str(e)}` 的粗粒度做法

### 6.2 `tests/unit/organs/D-Gateway/test_mcp_server.py`

应从“打补丁 `Router.call_async`”为主，调整为更贴近设计目标的 focused tests：

- registry 命中时走 handler
- unknown tool 返回稳定错误
- `_ParamError` 返回稳定参数错误
- 普通 handler 异常返回稳定 runtime 错误

如果现有测试文件承载不清晰，可以拆出一个更窄的 response-format test；否则优先在现有文件内完成。

## 7. Non-goals

- 不重写 `organs/D_Gateway/organs/mcp_tools.py` 中现有 tool handlers
- 不引入新的 registry metadata schema
- 不重做 `MCPServerManager` / HTTP transport
- 不扩到 auth / governance / SSE / daemon lifecycle
- 不做 MCP 全链路架构调整

## 8. Success criteria

本轮完成后应满足：

1. `handle_tool_call()` 不再依赖 `bos://ext/tool/{name}` 作为主 dispatch 路径
2. registry 命中、unknown tool、参数错误、handler runtime failure 都有稳定结果面
3. `test_mcp_server.py` 之类 focused unit tests 能直接锁住这些行为
4. 改动保持在 server adapter + focused tests 范围内，不扩散到 broader MCP redesign

## 9. Validation

- focused unit tests for `BosMcpServer`
- relevant MCP response-format tests if touched
- repository-required gates after implementation plan execution

## ✅ 验证与测试

```bash
.venv/bin/python -m pytest tests/unit/organs/D-Gateway/test_mcp_server.py tests/unit/organs/D-Gateway/test_mcp_server_response_format.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- target implementation：`organs/D_Gateway/organs/mcp_server.py`
- registry source：`organs/D_Gateway/organs/mcp_tools.py`
- primary tests：`tests/unit/organs/D-Gateway/test_mcp_server.py`

## 🔄 如何更新本文件

- 如果后续范围扩大到 registry metadata 或 broader MCP architecture，应拆成新的 spec。
- 如果只是继续加 `BosMcpServer` 的边界测试，可在不扩 scope 的前提下补充本文件的 success criteria / validation。
