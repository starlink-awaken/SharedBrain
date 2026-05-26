---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-18'
Authority: docs/AGENTS.md
Layer: L3
Domain: operations
Summary: Troubleshooting workflow and diagnostics checklist for SharedBrain B-OS.
Tags:
- operations
- troubleshooting
- diagnostics
- diagnosis
---

## 0. 形式化摘要 ≝

```logic
Document(TroubleshootingGuide) :
    Define(Goal)    : 提供统一的问题定位方法论和常见故障诊断路径
    Define(Scope)   : 诊断流程、信息收集、症状分类与执行前证据整理
□ (Troubleshooting_Clear ↔ Operators_can_move_from_symptom_to_root_cause_with_a_clear_handoff)
Constraint: "[!!] Troubleshooting guidance must separate diagnosis from remediation"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户遇到部署、运行或 CLI 异常时，可先用本页组织排查顺序。
>
> **使用时机**:
> 1. 需要系统性排查故障时
> 2. 需要整理 incident postmortem 的分析路径时
>
> **禁止行为**:
> - 不要跳过信息收集直接给结论式修复建议
# 故障排查指南

> **文档类型**: P0 - 故障排查标准
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)
> **Boundary / handoff**:
> - 本页负责 diagnosis：信息收集、症状归类、根因假设、执行前证据整理。
> - remediation / restart / rollback / continuity validation 必须切换到 `docs/03-operations/runbook.md`。
> - incident closure、evidence filing、follow-up owner 与 done criteria 必须切换到 `docs/03-operations/ops-governance-workflow.md`。

## 排查方法论

### 诊断流程

```
问题报告
    │
    ▼
1. 收集信息
   - 错误日志
   - 监控指标
   - 复现步骤
    │
    ▼
2. 定位范围
   - 单个组件 or 全局
   - 偶发 or 持续
   - 新功能 or 现有功能
    │
    ▼
3. 深入分析
   - 查看相关日志
   - 检查配置
   - 复现问题
    │
    ▼
4. 判定执行边界
   - 识别是否需要 restart / rollback / restore
   - 记录建议切换的 runbook step
   - 整理执行前证据
    │
    ▼
5. 交接与闭环
   - 在 `docs/03-operations/runbook.md` 执行操作
   - 在 `docs/03-operations/ops-governance-workflow.md` 归档证据与总结
```

### 诊断边界原则

- 本页保留“如何判断发生了什么”，不保留“逐步执行修复”的 canonical 命令链。
- 当诊断结果已经足够支持 operator 动作时，记录症状、证据、影响范围、候选根因，然后切换到 `docs/03-operations/runbook.md`。
- 当 runbook 执行完成，需要补齐 closure、审批、evidence filing 或后续行动 owner 时，切换到 `docs/03-operations/ops-governance-workflow.md`。

### 信息收集清单

```bash
# 1. 服务状态
docker compose ps

# 2. 最近日志
docker compose logs --tail=100

# 3. 资源使用
docker stats

# 4. 网络连接
docker compose exec harness-core curl -v http://postgres:5432

# 5. 配置文件
cat .env
cat docker-compose.yml
```
## API 问题

### 症状 1: API 无响应

**诊断**:
```bash
# 检查 API 端点
curl -v http://localhost:8000/health

# 查看 API 日志
docker compose logs harness-core | grep -i "api\|request"
```

**诊断后交接**:
```bash
# 1. 补充执行前证据
docker stats harness-core

# 2. 确认进程是否仍然存活
docker compose exec harness-core ps aux
```

- 若确认需要 restart 或 recovery，转到 `docs/03-operations/runbook.md` 执行对应步骤。
- 若 incident 需要留档，记录 API health probe、日志摘录与影响范围，然后转到 `docs/03-operations/ops-governance-workflow.md`。

### 症状 2: API 响应慢

**诊断**:
```bash
# 测量响应时间
time curl http://localhost:8000/health

# 查看慢请求日志
docker compose logs harness-core | grep "slow\|timeout"
```

**诊断后交接**:
```bash
# 1. 保留性能证据，供后续 runbook / owner 判断动作
docker compose exec postgres psql -U bos -d sharedbrain -c "SELECT * FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 5"

# 2. 补充缓存侧慢路径证据
docker compose exec redis redis-cli SLOWLOG GET 10
```

- 本页到此为止：只输出瓶颈证据、影响面与候选根因。
- 若需要扩容、重启、回滚或其他执行动作，转到 `docs/03-operations/runbook.md`。

### 症状 3: 500 内部错误

**诊断**:
```bash
# 查看详细错误
curl -v http://localhost:8000/api/v1/tasks

# 查看 traceback
docker compose logs harness-core | grep -A 20 "Traceback"
```

**常见原因 / 交接提示**:

| 错误类型 | 原因 | 诊断后动作 |
|---------|------|---------|
| ImportError | 模块未找到 | 记录缺失模块、调用路径与首次出现时间；如需修复环境，转 `docs/03-operations/runbook.md` |
| KeyError | 字典键不存在 | 记录触发输入、缺失键名与受影响接口；closure evidence 转 `docs/03-operations/ops-governance-workflow.md` |
| ConnectionError | 外部服务不可用 | 记录依赖服务状态与失败方向；执行恢复动作转 `docs/03-operations/runbook.md` |
## Redis 问题

### 症状 1: 内存不足

**诊断**:
```bash
# 查看内存使用
docker compose exec redis redis-cli INFO memory

# 查看大键
docker compose exec redis redis-cli --bigkeys
```

**诊断后交接**:
```bash
# 记录当前 Redis memory profile，作为 runbook 执行前基线
docker compose exec redis redis-cli INFO stats
```

- 本页只确认是否存在 bigkeys / memory pressure。
- 如需调参、清理或恢复动作，转到 `docs/03-operations/runbook.md`。

### 症状 2: 持久化失败

**诊断**:
```bash
# 检查持久化状态
docker compose exec redis redis-cli INFO persistence

# 查看 RDB 文件
ls -la redis_data/
```

**诊断后交接**:
```bash
# 检查磁盘空间并记录 persistence 失败时的存储状态
df -h redis_data/
```

- 将 persistence 状态、磁盘容量与最近异常日志带到 `docs/03-operations/runbook.md`。
- 若需要归档 incident 证据或 owner follow-up，转到 `docs/03-operations/ops-governance-workflow.md`。
## 性能问题

### 症状 1: CPU 使用率高

**诊断**:
```bash
# 查看 CPU 使用
docker stats harness-core

# 查看进程 CPU
docker compose exec harness-core top
```

**诊断后交接**:
```bash
# 如需进一步采样，可在变更 owner 协作下使用 cProfile 或 py-spy 收集证据
```

- 本页负责确认 CPU hotspot 是否存在，不在此页定义优化或变更执行路径。
- 需要执行资源调整、回滚或重启时，转到 `docs/03-operations/runbook.md`。

### 症状 2: 内存泄漏

**诊断**:
```bash
# 观察内存增长
watch -n 5 'docker stats --no-stream harness-core'

# 检查 Python 内存
docker compose exec harness-core python3 -c "import tracemalloc; tracemalloc.start(); ..."
```

**诊断后交接**:
```bash
# 如需补充 Python 侧证据，可继续采集 gc / tracemalloc snapshot
```

- 记录内存增长曲线、可疑对象与复现窗口。
- 若 operator 决定执行 restart 或 recovery，转到 `docs/03-operations/runbook.md`；若要形成 closure record，转到 `docs/03-operations/ops-governance-workflow.md`。

## Graphify / Ollama 问题

### 症状 1: `graphify extract --backend ollama` 在 semantic 阶段全部 chunk failed

**典型日志**:

```text
[graphify] chunk 1/94 failed: Gemini/Kimi/Ollama/OpenAI-compatible extraction requires the openai package
```

**诊断**:

```bash
# 1. 看 graphify 实际跑在哪个 Python 上
head -n 1 "$(command -v graphify)"

# 2. 用仓库内 guardrail 直接检查 tool env
python3 scripts/governance/check_graphify_tool_env.py

# 3. 如需手动确认，直接探测 shebang 指向的 Python
/Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3 - <<'PY'
import importlib.util
for name in ("graphify", "openai"):
    print(name, bool(importlib.util.find_spec(name)))
PY
```

**根因**:

- `graphify` 通常运行在 `uv tool` 的独立环境，而不是仓库 `python3` 或系统 site-packages
- 因此仓库 `requirements*.txt` 正常、系统 Python 可导入，并不代表 `graphify` 的 tool env 具备 `openai`
- 当 `--backend ollama` 走到 graphify 的 OpenAI-compatible adapter 时，如果 tool env 缺 `openai`，semantic extraction 会整批失败

**诊断后交接**:

```bash
# 1. 记录当前 guardrail 结果
python3 scripts/governance/check_graphify_tool_env.py

# 2. 保留 tool-env 缺失依赖的直接证据
head -n 1 "$(command -v graphify)"
```

- 若确认是 tool env 缺失依赖，转到 `docs/03-operations/runbook.md` 选择对应的恢复/修复步骤，不在本页直接执行安装。
- 将失败日志、guardrail 输出与影响范围带到 `docs/03-operations/ops-governance-workflow.md` 做 closure/evidence filing。

**预期诊断结果**:

- `check_graphify_tool_env.py` 输出 `graphify tool env healthy`
- 或者明确指出缺失依赖位于 `graphify` 的独立 tool env，而不是仓库运行时
## 升级支持

如果以上步骤无法解决问题:

1. 收集所有诊断信息
2. 标注已经切换或准备切换的 `docs/03-operations/runbook.md` step
3. 在 `docs/03-operations/ops-governance-workflow.md` 中归档错误日志、复现步骤与 owner
4. 再决定是否查看 GitHub Issues 或联系技术支持
**签署**: @Prime
**日期**: 2026-05-18
**版本**: 1.0.0

## 🗺️ 位置与职责

本文件是 SharedBrain 的 canonical troubleshooting guide，负责沉淀常见故障症状、诊断路径、证据收集与 runbook / workflow handoff 语义。

## 📁 路由表

- 本文件：`docs/03-operations/troubleshooting.md`
- 启动与环境准备：`docs/03-operations/bootstrap.md`
- 健康检查：`docs/03-operations/health-check.md`
- 运维运行手册：`docs/03-operations/runbook.md`
- 兼容入口：`docs/40-operations/60-troubleshooting-guide.md`

## ✍️ 操作规范

- 先记录症状和诊断命令，不在本页展开 canonical remediation 步骤；不要只写结论。
- 命令示例优先使用仓库内已有入口与脚本。
- 新增故障条目时，必须包含“症状 / 诊断 / 根因 / 诊断后交接”。

## 🔗 依赖关系

- 依赖 `docs/AGENTS.md` 提供文档治理约束。
- 依赖 `scripts/governance/check_graphify_tool_env.py` 提供 graphify tool-env 诊断入口。
- 被 operator runbook、ops governance workflow 和兼容 troubleshooting 入口引用。

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/troubleshooting.md
```

## 📚 文档位置

- Canonical operations docs：`docs/03-operations/`
- Compatibility entry：`docs/40-operations/60-troubleshooting-guide.md`
- Repo docs navigator：`docs/AGENTS.md`

## 🔄 如何更新本文件

- 新增故障案例时，同步更新 `Updated:` 字段。
- 若引入新的诊断脚本或 canonical 运维入口，更新“路由表”和“依赖关系”。
- 修改后运行 `context_compiler --validate` 确认结构和内容都可用。
