---
RFC-ID: RFC-2026-009
Title: Epoch Delta: Behavioral Immunity & Sacred Path Shield
Status: PROPOSED
Author: '@Prime'
Created: '2026-03-13'
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# RFC-009: 行为免疫与圣地路径保护协议

## 1. 背景
B-OS 现有的运行时保护仅限于子进程拦截。恶意 Agent 仍可通过原生文件 IO 操作绕过监控，破坏系统根基。

## 2. 详细设计

### 2.1 圣地路径 (Sacred Paths)
系统定义以下路径为“圣地”，非核心进化任务严禁修改：
- `**/.env`
- `**/.git/**`
- `bin/**`
- `nucleus/**`
- `config/**`

### 2.2 行为拦截逻辑
升级 `sys.addaudithook` 捕获以下事件：
- `open`: 如果模式包含 `w`, `a`, `x` 且目标路径在圣地列表中。
- `os.remove` / `os.unlink`: 目标路径在圣地列表中。
- `os.rename`: 源或目标在圣地列表中。

### 2.3 异常判定与溯源
当拦截触发时：
1. **获取溯源信息**：关联当前的 `trace_id` 和 `parent_span_id`。
2. **熔断处置**：立即对该 `trace_id` 触发 `RFC-004` 隔离，并上报 `D-Immunity`。
3. **报错信息**：抛出 `SacredPathViolationError`。

## 3. 验证场景
- 模拟恶意 Agent 尝试 `open(".env", "w")`，验证是否被物理阻断。
- 验证 `D-Genesis` 在执行受控重构时（带有授权 Trace）是否能正常工作。

## 4. 安全考虑
- 性能：路径匹配必须极其高效（使用 Trie 或预编译正则）。
- 绕过：拦截 C 级 `fopen` 等需要更深层的 eBPF 支持，本阶段先完成 Python 层的物理隔离。
