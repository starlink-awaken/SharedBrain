# SharedBrain 用户指南

> **版本**: 2.0.0 | **更新日期**: 2026-03-02 | **面向**: 最终用户

## 概述

本指南帮助你理解如何使用 SharedBrain 系统完成日常任务。无论你是开发者、研究者还是知识工作者，都能从这个数字生命系统中获益。

## 核心使用场景

### 1. 智能任务执行

通过 Agent 完成复杂任务：

```bash
# 代码分析任务
python3 -m organs.D_Execution execute \
  --worker @Worker-CodeAnalyzer \
  --task "analyze_project" \
  --params '{"path": "./src", "depth": 3}'

# 文档生成任务
python3 -m organs.D_Execution execute \
  --worker @Worker-DocGen \
  --task "generate_api_docs" \
  --params '{"input": "./api", "output": "./docs/api"}'
```

### 2. 知识管理

存储和检索知识：

```bash
# 添加知识条目
python3 -m organs.D_Memory add \
  --title "微内核架构设计" \
  --content "微内核架构将系统功能分为核心层和功能域..." \
  --tags "architecture,design,microkernel"

# 搜索知识
python3 -m organs.D_Memory search "微内核" --limit 10

# 查看知识详情
python3 -m organs.D_Memory get --id <knowledge_id>
```

### 3. 资源管理

查看和管理系统资源：

```bash
# 查看 EU 余额
python3 -m organs.D_Economy balance @MyAccount

# 查看交易历史
python3 -m organs.D_Economy transactions @MyAccount --limit 20

# 查看系统资源使用
python3 -m organs.D_Execution resources
```

## 使用 BOS-URI

BOS-URI 是 SharedBrain 的统一资源访问协议。

### 基本语法

```
bos://domain/resource/action?params
```

### 常用示例

```python
from organs.D_Execution import bos_call

# 查询系统状态
status = bos_call("bos://execution/status")

# 搜索记忆
results = bos_call("bos://memory/search", {"query": "architecture"})

# 查询余额
balance = bos_call("bos://economy/balance", {"account": "@MyAccount"})

# 执行 Agent 任务
result = bos_call("bos://agent/worker-cli/execute", {
    "task": "code_review",
    "params": {"file": "main.py"}
})
```

### 域列表

| 域 | 用途 | 示例 URI |
|---|------|---------|
| execution | 任务执行 | `bos://execution/status` |
| economy | 能量管理 | `bos://economy/balance` |
| memory | 知识检索 | `bos://memory/search` |
| immunity | 安全审计 | `bos://immunity/audit` |
| genesis | 系统自举 | `bos://genesis/bootstrap` |

## 使用 Worker Agent

### 查看可用 Workers

```bash
# 列出所有 Worker
python3 -m organs.D_Execution list-workers

# 输出示例：
# @Worker-CLI          - CLI 智能体
# @Worker-CodeAnalyzer - 代码分析器
# @Worker-DocGen       - 文档生成器
# @Worker-TestRunner   - 测试运行器
```

### 查看 Worker 详情

```bash
python3 -m organs.D_Execution worker-info @Worker-CLI

# 输出：
# Worker ID: @Worker-CLI
# Type: cli_agent
# Status: active
# Capabilities:
#   - code_analysis
#   - file_operations
#   - git_operations
# EU Cost: 10 per task
# Success Rate: 95%
```

### 调用 Worker

```python
from organs.D_Execution import execute_task

# 执行任务
result = execute_task(
    worker_id="@Worker-CLI",
    task_name="analyze_code",
    params={
        "file": "main.py",
        "checks": ["syntax", "style", "complexity"]
    }
)

print(f"Status: {result['status']}")
print(f"Output: {result['output']}")
print(f"EU Consumed: {result['eu_consumed']}")
```

## 使用工具 (Tools)

### 查看可用工具

```bash
# 列出所有工具
python3 -m organs.D_Execution list-tools

# 输出示例：
# docker  - Docker 容器管理
# gh      - GitHub CLI
# ollama  - 本地 LLM 服务
```

### 调用工具

```python
from organs.D_Execution import call_tool

# 调用 GitHub CLI
result = call_tool(
    tool_id="gh",
    command="repo view",
    params={"repo": "owner/repo"}
)

# 调用 Docker
result = call_tool(
    tool_id="docker",
    command="ps",
    params={"all": True}
)
```

## 能量系统 (EU)

### 理解 EU

EU (Energy Unit) 是系统的能量单位。所有操作都需要消耗 EU：

- 简单查询：1-5 EU
- 中等任务：10-50 EU
- 复杂任务：50-200 EU

### 获取 EU

```bash
# 开发模式：手动充值
python3 -m organs.D_Economy recharge @MyAccount 1000

# 生产模式：通过高质量产出获得 Nectar 奖励
# Nectar 会自动转换为 EU
```

### 查看消耗

```bash
# 查看交易历史
python3 -m organs.D_Economy transactions @MyAccount

# 输出示例：
# Date       | Type    | Amount | Balance | Description
# 2026-03-02 | consume | -10    | 990     | Task: analyze_code
# 2026-03-02 | reward  | +15    | 1005    | Nectar: high_quality_output
```

## 记忆系统

### 添加记忆

```python
from organs.D_Memory import add_memory

# 添加短期记忆
add_memory(
    title="项目会议纪要",
    content="讨论了微内核架构的优化方案...",
    tags=["meeting", "architecture"],
    memory_type="short_term"
)

# 添加长期记忆
add_memory(
    title="架构设计原则",
    content="1. 高内聚低耦合 2. 单一职责...",
    tags=["architecture", "principles"],
    memory_type="long_term"
)
```

### 搜索记忆

```python
from organs.D_Memory import search_memory

# 关键词搜索
results = search_memory(
    query="微内核架构",
    limit=10,
    memory_type="all"  # short_term, long_term, or all
)

for result in results:
    print(f"{result['title']}: {result['relevance_score']}")
```

### 查看记忆

```python
from organs.D_Memory import get_memory

# 获取特定记忆
memory = get_memory(memory_id="mem_12345")
print(f"Title: {memory['title']}")
print(f"Content: {memory['content']}")
print(f"Created: {memory['created_at']}")
print(f"Tags: {', '.join(memory['tags'])}")
```

## Symphony 协同工作流

当你提交复杂任务时，系统会自动启动 Symphony 协同流程。

### 4 个阶段

1. **Anchoring (锚定)**
   - 系统理解你的任务目标
   - 识别所需资源和能力
   - 你会看到：`[Symphony] Phase 1: Anchoring...`

2. **Scaffolding (脚手架)**
   - 系统分解任务并规划
   - 分配 Workers 和资源
   - 你会看到：`[Symphony] Phase 2: Scaffolding...`

3. **Implementation (实现)**
   - 多个 Workers 并行执行
   - 实时协调和同步
   - 你会看到：`[Symphony] Phase 3: Implementation...`

4. **Polishing (打磨)**
   - 质量检查和优化
   - 整合结果并交付
   - 你会看到：`[Symphony] Phase 4: Polishing...`

### 监控进度

```bash
# 查看当前任务
python3 -m organs.D_Execution current-tasks

# 查看任务详情
python3 -m organs.D_Execution task-status <task_id>
```

## 安全与权限

### 沙盒隔离

所有操作都在 BaseMembrane 沙盒中执行：

- 文件系统访问受限
- 网络访问需要授权
- 危险操作自动拦截

### 审计日志

```bash
# 查看审计日志
python3 -m organs.D_Immunity audit-log --limit 50

# 查看特定操作的审计
python3 -m organs.D_Immunity audit-log --operation "file_write"
```

### 权限管理

```bash
# 查看当前权限
python3 -m organs.D_Immunity permissions @MyAccount

# 请求额外权限（需要管理员批准）
python3 -m organs.D_Immunity request-permission \
  --permission "network_access" \
  --reason "需要访问外部 API"
```

## 常见工作流

### 工作流 1: 代码审查

```bash
# 1. 提交代码审查任务
python3 -m organs.D_Execution execute \
  --worker @Worker-CodeReviewer \
  --task "review_code" \
  --params '{"files": ["src/**/*.py"], "checks": ["style", "security", "performance"]}'

# 2. 查看审查结果
python3 -m organs.D_Memory search "code_review" --recent

# 3. 应用建议（如果需要）
python3 -m organs.D_Execution execute \
  --worker @Worker-CodeFixer \
  --task "apply_fixes" \
  --params '{"review_id": "rev_12345"}'
```

### 工作流 2: 文档生成

```bash
# 1. 分析代码结构
python3 -m organs.D_Execution execute \
  --worker @Worker-CodeAnalyzer \
  --task "analyze_structure" \
  --params '{"path": "./src"}'

# 2. 生成文档
python3 -m organs.D_Execution execute \
  --worker @Worker-DocGen \
  --task "generate_docs" \
  --params '{"analysis_id": "ana_12345", "format": "markdown"}'

# 3. 保存到记忆库
python3 -m organs.D_Memory add \
  --title "API 文档" \
  --content-file "./docs/api.md" \
  --tags "documentation,api"
```

### 工作流 3: 知识提取

```bash
# 1. 从文档中提取知识
python3 -m organs.D_Execution execute \
  --worker @Worker-KnowledgeExtractor \
  --task "extract_knowledge" \
  --params '{"source": "./docs/*.md"}'

# 2. 结构化存储
python3 -m organs.D_Memory batch-add \
  --input "./extracted_knowledge.json"

# 3. 建立关联
python3 -m organs.D_Memory link \
  --from "mem_12345" \
  --to "mem_12346" \
  --relation "related_to"
```

## 最佳实践

### 1. 合理使用 EU

- 优先使用缓存的结果
- 批量操作而非逐个执行
- 选择合适的 Worker（不要大材小用）

### 2. 组织记忆

- 使用清晰的标题和标签
- 定期整理和归档
- 建立知识之间的关联

### 3. 监控系统状态

- 定期检查 EU 余额
- 关注系统资源使用
- 查看审计日志

### 4. 利用 Symphony

- 对复杂任务使用 Symphony
- 信任系统的任务分解
- 监控但不过度干预

## 故障排查

### 任务执行失败

```bash
# 1. 查看任务日志
python3 -m organs.D_Execution task-log <task_id>

# 2. 检查 Worker 状态
python3 -m organs.D_Execution worker-status @Worker-XXX

# 3. 重试任务
python3 -m organs.D_Execution retry-task <task_id>
```

### EU 余额不足

```bash
# 开发模式：充值
python3 -m organs.D_Economy recharge @MyAccount 1000

# 生产模式：提高产出质量以获得更多 Nectar
```

### 记忆检索不准确

```bash
# 1. 使用更精确的关键词
python3 -m organs.D_Memory search "微内核 AND 架构" --exact

# 2. 使用标签过滤
python3 -m organs.D_Memory search "架构" --tags "design,microkernel"

# 3. 重建索引
python3 -m organs.D_Memory reindex
```

## 获取帮助

- **文档**: 查看 [文档导航](./00-文档导航.md)
- **FAQ**: 参考 [常见问题](./61-FAQ.md)
- **API**: 查看 [API 参考](./24-API参考.md)
- **社区**: 加入 SharedBrain 社区
- **支持**: 联系 @Prime

---

**下一步**: 
- 学习 [Agent 使用手册](./31-Agent使用手册.md)
- 了解 [开发者指南](./40-开发者指南.md)
- 查看 [最佳实践](./62-最佳实践.md)
