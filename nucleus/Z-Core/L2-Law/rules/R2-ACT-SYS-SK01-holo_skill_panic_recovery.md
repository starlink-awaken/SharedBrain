---
Archetype_Source: Z-Spore/archetypes/skills/holo_skill_panic_recovery.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-SK01-holo_skill_panic_recovery.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md

---

# 🚨 全息技能：Panic 自救 (Panic Recovery Protocol)
## 0. 形式化摘要 ≝

```logic
Law ≡ Constraint + Enforcement + Penalty
Protocol ≡ Procedure + Validation + Audit
Authority ≡ Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
```



## 技能定义

本技能定义了系统发生 Panic/崩溃/失控状态时的标准自救指令集。
遵循"止血优先，溯源其次，预防最后"原则。

## 触发条件

- 进程崩溃 / OOM / 段错误
- 数据库不一致或锁死
- 关键守护进程意外终止
- EU 余额耗尽导致系统降级
- Agent 无响应超过 30 秒

## 自救指令集（优先级顺序执行）

### 🔴 Phase 0 — 止血（立即执行，<30s）

```
步骤：
1. 保存现场日志：dmesg | tail -50 > /tmp/panic_dump.log
2. 隔离故障节点（向 Prime 发 MCP 消息通报）
3. 检查 EU 余额，若 < 1000 立即触发应急充值
```

### 🟡 Phase 1 — 稳定（<5min）

```
步骤：
1. 重启崩溃进程（最多重试 3 次，退避 10/20/30s）
2. 验证数据完整性：
   - EnergyLedger().validate_internal_state()
   - HoloMemory().validate_internal_state()
3. 清理僵尸锁文件（*.lock, .git/index.lock）
```

### 🟢 Phase 2 — 溯源（<30min）

```
诊断检查清单：
  □ bos_runtime.log 最后 200 行
  □ mcp_server.log 最后 100 行
  □ EU 账本最近 10 条操作是否异常扣费
  □ HoloMemory WM 是否溢出（wm_size >= MAX_WM_SIZE）
  □ D-Immunity 审计日志是否有 BLOCKED 事件
  □ Z-Microkernel/organs/ 所有 symlink 是否完整
```

### 🔵 Phase 3 — 预防（下个 Sprint）

```
根因分析（5-Why）：
  Why 1: 什么直接导致了 Panic？
  Why 2: 为什么该组件没有捕获这个错误？
  Why 3: 为什么监控没有提前告警？
  Why 4: 为什么测试没有覆盖这个场景？
  Why 5: 根本制度/流程缺失是什么？

输出：RFC 提案 或 测试补丁，写入 .agent/inbox/
```

## 参数

| 参数 | 类型 | 描述 |
|------|------|------|
| `PANIC_TYPE` | enum(crash/oom/deadlock/eu_exhaust/agent_timeout) | Panic 类型 |
| `AFFECTED_MODULE` | path | 故障模块路径 |
| `SEVERITY` | enum(P0/P1/P2) | 严重级别 |