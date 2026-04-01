---
Type: Markdown
Status: Active
Version: 1.0.0
Owner: @Prime
Layer: D-Immunity
Constraint: [!!] Immunity 域文档定义安全防护规则，修改需要安全评审
Summary: '安全规范 - 定义 B-OS 的安全策略和协议'
Tags:
- immunity
- security
Authority: organs/D-Immunity/AGENTS.md
---

# Alpha Security (A4)
## 0. 形式化摘要 ≝

```logic
Immunity ≡ Defense + Audit + Quarantine
Security ≡ Authentication + Authorization + Encryption
Integrity ≡ Validation + Verification + Enforcement
Authority ≡ nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
```



本文件描述 Alpha 阶段的最小安全增强实现：RBAC 权限控制与敏感信息过滤，并给出当前接入点。

## 1. RBAC

实现位置：`organs/D-Immunity/rbac.py`

角色：`admin` / `developer` / `reviewer` / `executor`

资源：`file` / `memory` / `workspace` / `audit`

动作：`read` / `write` / `execute` / `delete`

默认策略（Alpha）：
- `admin`：所有资源所有动作
- `developer`：`file(read/write/execute)`、`memory(read/write)`、`workspace(read/write/execute)`、`audit(read/execute)`
- `reviewer`：`file(read)`、`memory(read)`、`workspace(read)`、`audit(read/execute)`
- `executor`：`file(read)`、`memory(read/write)`、`workspace(read/write/execute)`、`audit(read)`

说明：Alpha 阶段不细分 memory 的 transient/private/shared，也不引入审计日志的强制落库（后续阶段由审计引擎统一接管）。

## 2. SecurityManager

实现位置：`organs/D-Immunity/security_manager.py`

提供两类能力：
- `check_permission(agent_id, resource, action)`：按 RBAC 策略判定，默认 deny 时抛 `PermissionError`
- `filter_sensitive_info(content)`：对写入内容执行脱敏（递归处理 dict/list/tuple；字符串做 inline 替换）

角色来源优先级：
1. 构造参数 `role_overrides[agent_id]`
2. 环境变量 `BOS_AGENT_ROLE` 或 `BOS_ROLE`
3. 环境变量 `BOS_ROLE_{AGENT_ID}`（agent_id 归一化为大写并将 `-` 替换为 `_`）
4. `archetype_loader.get_agent(agent_id)` 返回的 archetype 中的 `rbac_role` 或 `metadata.rbac_role`
5. 默认角色：`BOS_DEFAULT_ROLE`（缺省 `developer`）

## 3. 敏感信息过滤规则

两类触发：
- key 脱敏：当 dict 的 key 命中 `password|passphrase|api_key|secret|token`（大小写不敏感）时，value 直接替换为 `[REDACTED]`
- inline 脱敏：当字符串出现 `password=...` / `api_key:...` / `token:...` 等形式时，将值替换为 `[REDACTED]`

## 4. 当前接入点

Alpha 目标是“接口优先 + 最小侵入”，因此采用可选注入：

- `organs/D-Memory/organs/memory_manager.py`
  - `MemoryManager(..., security_manager=...)`
  - 在 `write_transient/write_private/write_shared/write_consensus` 写入前执行：权限校验 + 脱敏

- `organs/D-Execution/workspace_sandbox.py`
  - `WorkspaceSandbox(..., security_manager=...)`
  - 在 `enter/exit` 执行前进行 `workspace/execute` 权限校验

## 5. 测试

单测：`tests/test_security_manager.py`
